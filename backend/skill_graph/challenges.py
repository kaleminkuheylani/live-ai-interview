"""
Challenge Repository & Test-Case Runner
========================================
Design notes:

1. ChallengeRepository
   - In-memory dict keyed by challenge_id.
   - Loaded once at startup from seed_data.
   - Skills index (`_by_skill`) allows O(1) lookup of all challenges
     belonging to a given skill node.

2. ChallengeRunner
   - Validates a learner's submission against a Challenge's test suite.
   - Two validation strategies:
       a) `validate_output_match`  — exact / normalised stdout match
       b) `validate_variables`     — checks Python variable state
          reported by the Pyodide frontend via the variables dict.
   - Returns a `ChallengeResult` that the ML layer consumes to update
     the BKT state.
   - Does NOT execute any arbitrary code on the server — execution is
     handled entirely by Pyodide in the browser. The runner only
     compares the *outputs* reported back by the frontend.

3. HintDispenser
   - Reveals hints in order, enforcing that earlier hints must be
     revealed before later ones (prevents skipping to last hint).
   - XP cost is tracked here and returned so the router can deduct it.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from .models import (
    Challenge,
    ChallengeType,
    DifficultyLevel,
    Hint,
    SkillMasteryState,
    TestCase,
)

log = logging.getLogger(__name__)


# ── Challenge Repository ─────────────────────────────────────────────

class ChallengeRepository:
    """Thread-safe (read-only after init) challenge store."""

    def __init__(self) -> None:
        self._challenges: Dict[str, Challenge] = {}
        self._by_skill: Dict[str, List[str]]   = {}  # skill_id → [challenge_ids]

    def load(self, challenges: List[Challenge]) -> None:
        for ch in challenges:
            self._challenges[ch.challenge_id] = ch
            self._by_skill.setdefault(ch.skill_id, []).append(ch.challenge_id)
            # Sort by order_in_skill so progression is deterministic
            self._by_skill[ch.skill_id].sort(
                key=lambda cid: self._challenges[cid].order_in_skill
            )
        log.info("ChallengeRepository: loaded %d challenges across %d skills",
                 len(self._challenges), len(self._by_skill))

    def get(self, challenge_id: str) -> Optional[Challenge]:
        return self._challenges.get(challenge_id)

    def by_skill(self, skill_id: str) -> List[Challenge]:
        ids = self._by_skill.get(skill_id, [])
        return [self._challenges[cid] for cid in ids if cid in self._challenges]

    def by_difficulty(self, difficulty: DifficultyLevel) -> List[Challenge]:
        return [ch for ch in self._challenges.values() if ch.difficulty == difficulty]

    def all(self) -> List[Challenge]:
        return list(self._challenges.values())

    def __len__(self) -> int:
        return len(self._challenges)

    def __contains__(self, challenge_id: str) -> bool:
        return challenge_id in self._challenges


# ── Test-Case Validation Result ──────────────────────────────────────

@dataclass
class TestCaseOutcome:
    test_id:       str
    passed:        bool
    points_earned: int
    expected:      str = ""
    actual:        str = ""
    error:         str = ""


@dataclass
class ChallengeResult:
    challenge_id:   str
    skill_id:       str
    passed:         bool           # True only if ALL required test cases pass
    total_points:   int
    earned_points:  int
    test_outcomes:  List[TestCaseOutcome] = field(default_factory=list)
    feedback:       str            = ""
    hints_penalty:  int            = 0   # XP deducted for hints used
    time_penalty:   int            = 0   # XP deducted for exceeding time limit
    correct:        bool           = False  # alias for BKT binary signal

    def __post_init__(self) -> None:
        self.correct = self.passed


# ── Challenge Runner ─────────────────────────────────────────────────

class ChallengeRunner:
    """
    Stateless validator — all state lives in the caller.

    Public method:
      run(challenge, submission_output, submission_variables, answer) → ChallengeResult
    """

    # ── Public entry point ───────────────────────────────────────────

    def run(
        self,
        challenge: Challenge,
        *,
        output: Optional[str]           = None,
        variables: Optional[Dict]       = None,
        answer: Optional[str]           = None,   # for quiz
        time_taken_sec: Optional[int]   = None,
        hints_used: int                 = 0,
    ) -> ChallengeResult:

        if challenge.type == ChallengeType.QUIZ:
            return self._run_quiz(challenge, answer, hints_used)

        # coding_task / bug_fix / project share the same test runner
        return self._run_coding(challenge, output, variables or {}, time_taken_sec, hints_used)

    # ── Quiz ─────────────────────────────────────────────────────────

    def _run_quiz(
        self, challenge: Challenge, answer: Optional[str], hints_used: int
    ) -> ChallengeResult:
        correct_id = challenge.correct_option_id
        passed     = (answer is not None) and (answer.strip() == correct_id)
        earned     = challenge.points if passed else 0
        hints_pen  = sum(h.cost_xp for h in challenge.hints[:hints_used])
        feedback   = "Doğru cevap!" if passed else (
            f"Yanlış. Doğru cevap: {correct_id}" if correct_id else "Yanlış cevap."
        )
        return ChallengeResult(
            challenge_id=challenge.challenge_id,
            skill_id=challenge.skill_id,
            passed=passed,
            total_points=challenge.points,
            earned_points=max(0, earned - hints_pen),
            feedback=feedback,
            hints_penalty=hints_pen,
        )

    # ── Coding / Bug-fix / Project ───────────────────────────────────

    def _run_coding(
        self,
        challenge: Challenge,
        output: Optional[str],
        variables: Dict,
        time_taken_sec: Optional[int],
        hints_used: int,
    ) -> ChallengeResult:
        outcomes: List[TestCaseOutcome] = []
        total_pts = 0
        earned_pts = 0

        for tc in challenge.test_cases:
            total_pts += tc.points
            outcome = self._evaluate_test_case(tc, output, variables)
            outcomes.append(outcome)
            if outcome.passed:
                earned_pts += outcome.points_earned

        all_required_pass = all(
            o.passed for o, tc in zip(outcomes, challenge.test_cases)
            if not tc.is_hidden
        )

        hints_pen = sum(h.cost_xp for h in challenge.hints[:hints_used])
        time_pen  = 0
        if time_taken_sec and challenge.time_limit_sec:
            overage = time_taken_sec - challenge.time_limit_sec
            if overage > 0:
                # 1 XP per 10 s over limit, capped at 20% of points
                time_pen = min(int(overage / 10), int(challenge.points * 0.2))

        final_points = max(0, earned_pts - hints_pen - time_pen)
        feedback = self._build_feedback(outcomes, challenge.test_cases, all_required_pass)

        return ChallengeResult(
            challenge_id=challenge.challenge_id,
            skill_id=challenge.skill_id,
            passed=all_required_pass,
            total_points=total_pts,
            earned_points=final_points,
            test_outcomes=outcomes,
            feedback=feedback,
            hints_penalty=hints_pen,
            time_penalty=time_pen,
        )

    def _evaluate_test_case(
        self,
        tc: TestCase,
        output: Optional[str],
        variables: Dict,
    ) -> TestCaseOutcome:
        """
        Two-track evaluation:
          - If tc.expected_stdout   → compare normalised stdout.
          - If tc.expected_variables → compare reported Python variable state.
          Either track can be used; both must pass if both are set.
        """
        stdout_ok   = True
        variable_ok = True
        errors: List[str] = []

        # Track 1: stdout comparison
        if tc.expected_stdout is not None:
            actual_out = self._normalise(output or "")
            expected   = self._normalise(tc.expected_stdout)
            stdout_ok  = actual_out == expected
            if not stdout_ok:
                errors.append(f"Stdout mismatch — expected: {expected!r}, got: {actual_out!r}")

        # Track 2: variable state comparison
        if tc.expected_variables:
            for var_name, expected_val in tc.expected_variables.items():
                actual_val = variables.get(var_name)
                ok = self._compare_value(expected_val, actual_val)
                if not ok:
                    variable_ok = False
                    errors.append(
                        f"Variable '{var_name}' — expected {expected_val!r}, got {actual_val!r}"
                    )

        passed = stdout_ok and variable_ok
        return TestCaseOutcome(
            test_id=tc.test_id,
            passed=passed,
            points_earned=tc.points if passed else 0,
            expected=str(tc.expected_stdout or tc.expected_variables),
            actual=str(output or variables),
            error="; ".join(errors),
        )

    @staticmethod
    def _normalise(text: str) -> str:
        """Strip whitespace and normalise line endings for robust comparison."""
        return re.sub(r"\s+", " ", text.strip()).lower()

    @staticmethod
    def _compare_value(expected: object, actual: object) -> bool:
        """
        Flexible comparison that handles:
          - Type-coerced numerics (e.g. frontend sends float when int expected)
          - DataFrame shape dicts: {"rows": N, "cols": M}
          - List / tuple interoperability
        """
        if expected is None:
            return actual is None

        # Numeric tolerance: 0.01% relative or 1e-6 absolute
        if isinstance(expected, (int, float)):
            try:
                actual_f = float(actual)  # type: ignore[arg-type]
                expected_f = float(expected)
                if expected_f == 0:
                    return abs(actual_f) < 1e-6
                return abs(actual_f - expected_f) / abs(expected_f) < 0.001
            except (TypeError, ValueError):
                return False

        # DataFrame shape dict  {"rows": N, "cols": M}
        if isinstance(expected, dict) and "rows" in expected:
            if not isinstance(actual, dict):
                return False
            return (expected.get("rows") == actual.get("rows") and
                    expected.get("cols")  == actual.get("cols"))

        # List/tuple normalisation
        if isinstance(expected, (list, tuple)):
            if not isinstance(actual, (list, tuple)):
                return False
            return list(expected) == list(actual)

        return str(expected).strip() == str(actual).strip()

    @staticmethod
    def _build_feedback(
        outcomes: List[TestCaseOutcome],
        test_cases: List[TestCase],
        passed: bool,
    ) -> str:
        if passed:
            return "✅ Tüm test senaryoları geçildi!"
        failed = [o for o in outcomes if not o.passed]
        visible_failed = [
            (o, tc) for o, tc in zip(outcomes, test_cases)
            if not o.passed and not tc.is_hidden
        ]
        if not visible_failed:
            hidden_count = len(failed)
            return f"❌ {hidden_count} gizli test senaryosu başarısız. Çözümünüzü gözden geçirin."
        lines = ["❌ Bazı test senaryoları başarısız:"]
        for o, tc in visible_failed[:3]:
            lines.append(f"  • [{tc.test_id}] {o.error or 'Sonuç eşleşmedi.'}")
        return "\n".join(lines)


# ── Hint Dispenser ───────────────────────────────────────────────────

@dataclass
class HintRevealResult:
    hint:        Hint
    xp_cost:     int
    next_index:  Optional[int]  # index of the next unrevealed hint, if any


class HintDispenser:
    """
    Stateless hint management — caller must persist `revealed_indices`.

    Usage:
        result = HintDispenser.reveal(challenge, revealed_so_far=set(), requested_index=0)
    """

    @staticmethod
    def reveal(
        challenge: Challenge,
        revealed_so_far: Set[int],
        requested_index: int,
    ) -> Optional[HintRevealResult]:
        """
        Reveals hint at `requested_index` only if all previous hints
        (indices 0 .. requested_index-1) have already been revealed.
        Returns None if the index is invalid or ordering is violated.
        """
        hints = sorted(challenge.hints, key=lambda h: h.index)
        if requested_index >= len(hints):
            return None

        # Enforce sequential reveal: all prior indices must be revealed
        for i in range(requested_index):
            if i not in revealed_so_far:
                return None  # cannot skip

        hint = hints[requested_index]
        next_i = hints[requested_index + 1].index if requested_index + 1 < len(hints) else None
        return HintRevealResult(hint=hint, xp_cost=hint.cost_xp, next_index=next_i)
