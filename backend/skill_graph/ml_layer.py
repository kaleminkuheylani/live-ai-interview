"""
ML Layer — Knowledge Tracing, Adaptive Difficulty & Recommendation
===================================================================

Three cooperating components:

1. BKTEngine  (Bayesian Knowledge Tracing)
   ──────────────────────────────────────
   Classical 4-parameter BKT model per (user, skill) pair.
   State vector: P(L_t) — probability that the learner has mastered skill k
   at time t given the observation sequence.

   Update equations (standard BKT):
     P(correct | L_t=1) = 1 - P(S)               # mastered but slipped
     P(correct | L_t=0) = P(G)                    # not mastered but guessed

     P(L_t | correct) = P(L_{t-1}) * (1-P(S)) /
                        [P(L_{t-1})*(1-P(S)) + (1-P(L_{t-1}))*P(G)]

     P(L_t | wrong)   = P(L_{t-1}) * P(S) /
                        [P(L_{t-1})*P(S) + (1-P(L_{t-1}))*(1-P(G))]

     P(L_{t+1})       = P(L_t) + (1 - P(L_t)) * P(T)

   Numerical stability: all probabilities are clamped to [ε, 1-ε]
   before the update to avoid division-by-zero in the normalisation
   denominator. ε = 1e-6 is small enough to be meaningless in practice.

2. AdaptiveDifficultyEngine
   ─────────────────────────
   Adjusts the recommended challenge difficulty based on current
   P(mastery) and recent rolling accuracy.

   Heuristic table (designed to match learning science literature):
     P(mastery) < 0.4                 → BEGINNER
     0.4 ≤ P(mastery) < 0.65          → INTERMEDIATE
     0.65 ≤ P(mastery) < 0.85         → ADVANCED
     P(mastery) ≥ 0.85                → EXPERT

   These thresholds are parameterised so they can be tuned in config
   without changing model code.

3. RecommendationEngine
   ──────────────────────
   Selects the single best (skill, challenge) pair to present next.
   Strategy (priority ordered):
     1. Find all "unlockable" skills (all prereqs mastered, skill not yet mastered).
     2. Among unlockable skills, pick the one with the highest urgency score:
           urgency = (1 - p_mastery) * prereq_weight_sum
        This prioritises skills that are close to mastery AND are prerequisites
        for many other skills (high "betweenness" proxy).
     3. Within the chosen skill, pick the first incomplete challenge
        whose difficulty matches the adaptive recommendation.
     4. If no adaptive match, fall back to the easiest incomplete challenge.
"""

from __future__ import annotations

import logging
import math
from typing import Dict, List, Optional, Set, Tuple

from .graph import SkillGraph
from .challenges import ChallengeRepository, ChallengeResult
from .models import (
    DifficultyLevel,
    MasteryStatus,
    RecommendationResponse,
    SkillMasteryState,
    SkillNode,
    UserSkillGraphState,
)

log = logging.getLogger(__name__)

_EPSILON = 1e-6  # numerical stability floor

_MASTERY_THRESHOLDS: Dict[str, float] = {
    "practiced": 0.60,
    "mastered":  0.90,
}

_DIFFICULTY_THRESHOLDS: List[Tuple[float, DifficultyLevel]] = [
    (0.40, DifficultyLevel.BEGINNER),
    (0.65, DifficultyLevel.INTERMEDIATE),
    (0.85, DifficultyLevel.ADVANCED),
    (1.01, DifficultyLevel.EXPERT),          # sentinel upper bound
]


# ── Helper: clamp ────────────────────────────────────────────────────

def _clamp(value: float, lo: float = _EPSILON, hi: float = 1.0 - _EPSILON) -> float:
    return max(lo, min(hi, value))


# ── 1. BKT Engine ────────────────────────────────────────────────────

class BKTEngine:
    """
    Stateless BKT update engine.
    All state is stored in SkillMasteryState objects managed by the caller.
    """

    @staticmethod
    def update(
        state: SkillMasteryState,
        correct: bool,
    ) -> SkillMasteryState:
        """
        Apply one BKT observation (correct/incorrect) and return
        an updated SkillMasteryState (immutable update pattern).

        Returns a *new* SkillMasteryState instance so callers can
        diff old vs new for logging / optimistic UI updates.
        """
        p_l   = _clamp(state.p_mastery)
        p_t   = _clamp(state.p_transit)
        p_s   = _clamp(state.p_slip)
        p_g   = _clamp(state.p_guess)

        # ── Step 1: Posterior update given observation ───────────────
        if correct:
            # P(L_t | correct) using Bayes:
            p_correct_given_mastered    = 1.0 - p_s
            p_correct_given_not_mastered = p_g
        else:
            # P(L_t | wrong)
            p_correct_given_mastered    = p_s
            p_correct_given_not_mastered = 1.0 - p_g

        numerator   = p_l * p_correct_given_mastered
        denominator = numerator + (1.0 - p_l) * p_correct_given_not_mastered
        posterior   = _clamp(numerator / max(denominator, _EPSILON))

        # ── Step 2: Transition — P(L_{t+1}) ─────────────────────────
        new_p_mastery = _clamp(posterior + (1.0 - posterior) * p_t)

        # ── Step 3: Derive mastery status ───────────────────────────
        if new_p_mastery >= _MASTERY_THRESHOLDS["mastered"]:
            status = MasteryStatus.MASTERED
        elif new_p_mastery >= _MASTERY_THRESHOLDS["practiced"]:
            status = MasteryStatus.PRACTICED
        elif state.attempts_count > 0:
            status = MasteryStatus.IN_PROGRESS
        else:
            status = MasteryStatus.NOT_STARTED

        from datetime import datetime
        return SkillMasteryState(
            user_id         = state.user_id,
            skill_id        = state.skill_id,
            p_mastery       = new_p_mastery,
            p_transit       = p_t,
            p_slip          = p_s,
            p_guess         = p_g,
            attempts_count  = state.attempts_count + 1,
            correct_count   = state.correct_count + (1 if correct else 0),
            last_updated    = datetime.utcnow(),
            mastery_status  = status,
        )

    @staticmethod
    def batch_update(
        state: SkillMasteryState,
        results: List[bool],
    ) -> SkillMasteryState:
        """Apply a sequence of observations in order."""
        for correct in results:
            state = BKTEngine.update(state, correct)
        return state

    @staticmethod
    def default_state(user_id: str, skill_id: str) -> SkillMasteryState:
        """
        Initialise a fresh BKT state with literature-derived priors.
        P(L_0)=0.0 (unknown → conservative), P(T)=0.30, P(S)=0.10, P(G)=0.20.
        These can be overridden per-skill in SkillNode if needed.
        """
        return SkillMasteryState(
            user_id=user_id,
            skill_id=skill_id,
        )


# ── 2. Adaptive Difficulty Engine ────────────────────────────────────

class AdaptiveDifficultyEngine:
    """
    Maps current mastery probability → recommended challenge difficulty.
    Also accounts for recent accuracy trend (window = last 5 attempts).
    """

    @staticmethod
    def recommend_difficulty(state: SkillMasteryState) -> DifficultyLevel:
        """
        Primary signal: p_mastery.
        Secondary signal: rolling accuracy over last 5 attempts
          — if accuracy < 0.4 despite moderate p_mastery, step down one level.
        """
        base_level = AdaptiveDifficultyEngine._threshold_level(state.p_mastery)

        # Accuracy-based adjustment
        if state.attempts_count >= 3:
            if state.accuracy < 0.4:
                base_level = AdaptiveDifficultyEngine._step_down(base_level)
            elif state.accuracy > 0.85 and state.attempts_count >= 5:
                base_level = AdaptiveDifficultyEngine._step_up(base_level)

        return base_level

    @staticmethod
    def _threshold_level(p_mastery: float) -> DifficultyLevel:
        for threshold, level in _DIFFICULTY_THRESHOLDS:
            if p_mastery < threshold:
                return level
        return DifficultyLevel.EXPERT

    @staticmethod
    def _step_down(level: DifficultyLevel) -> DifficultyLevel:
        order = [
            DifficultyLevel.BEGINNER,
            DifficultyLevel.INTERMEDIATE,
            DifficultyLevel.ADVANCED,
            DifficultyLevel.EXPERT,
        ]
        idx = order.index(level)
        return order[max(0, idx - 1)]

    @staticmethod
    def _step_up(level: DifficultyLevel) -> DifficultyLevel:
        order = [
            DifficultyLevel.BEGINNER,
            DifficultyLevel.INTERMEDIATE,
            DifficultyLevel.ADVANCED,
            DifficultyLevel.EXPERT,
        ]
        idx = order.index(level)
        return order[min(len(order) - 1, idx + 1)]

    @staticmethod
    def pace_estimate_hours(state: SkillMasteryState, target_mastery: float = 0.9) -> float:
        """
        Estimate remaining study hours to reach `target_mastery`.
        Uses a geometric series approximation:
          Each "session" moves P(mastery) by p_transit * (1 - P(mastery)).
          We need k sessions such that cumulative probability ≥ target.

          Solving: 1 - (1 - p_transit)^k * (1 - p_mastery_0) ≥ target_mastery
          → k ≥ log(1 - target) / log(1 - p_transit)
        Multiply k by an estimated session length of 30 min.
        """
        p_remaining = max(0.0, target_mastery - state.p_mastery)
        if p_remaining <= 0:
            return 0.0
        if state.p_transit >= 1.0:
            return 0.5  # effectively instant

        sessions = math.log(1.0 - target_mastery) / math.log(1.0 - state.p_transit)
        adjusted = max(0.0, sessions - state.attempts_count)
        return round(adjusted * 0.5, 2)   # 0.5 h per session


# ── 3. Recommendation Engine ─────────────────────────────────────────

class RecommendationEngine:
    """
    Combines graph topology, BKT mastery states, and adaptive difficulty
    to select the single best next (skill, challenge) pair.
    """

    def __init__(self, graph: SkillGraph, repo: ChallengeRepository) -> None:
        self._graph = graph
        self._repo  = repo

    def recommend_next(
        self,
        user_state: UserSkillGraphState,
    ) -> RecommendationResponse:
        mastered: Set[str] = {
            sid for sid, ms in user_state.mastery_states.items()
            if ms.mastery_status == MasteryStatus.MASTERED
        }
        completed_challenges: Set[str] = set(user_state.completed_challenges)

        # 1. Candidate skills: unlockable (prereqs mastered, not yet mastered)
        candidates = self._graph.unlockable_skills(mastered)

        if not candidates:
            # All unlockable skills are mastered — suggest deepest unstarted
            candidates = [
                n for n in self._graph.get_all_nodes()
                if n.skill_id not in mastered
            ]
            if not candidates:
                return RecommendationResponse(
                    next_skill_id=None,
                    next_challenge_id=None,
                    reason="Tebrikler! Tüm skill'leri tamamladınız.",
                    estimated_mastery=1.0,
                    suggested_difficulty=DifficultyLevel.EXPERT,
                )

        # 2. Rank candidates by urgency
        best_skill = self._rank_candidates(candidates, user_state)

        # 3. Get mastery state for the chosen skill
        mastery_state = user_state.mastery_states.get(
            best_skill.skill_id,
            BKTEngine.default_state(user_state.user_id, best_skill.skill_id),
        )

        # 4. Recommended difficulty
        rec_difficulty = AdaptiveDifficultyEngine.recommend_difficulty(mastery_state)

        # 5. Pick the best incomplete challenge
        next_challenge = self._pick_challenge(
            best_skill.skill_id, completed_challenges, rec_difficulty
        )

        return RecommendationResponse(
            next_skill_id=best_skill.skill_id,
            next_challenge_id=next_challenge,
            reason=self._build_reason(best_skill, mastery_state, rec_difficulty),
            estimated_mastery=round(mastery_state.p_mastery, 3),
            suggested_difficulty=rec_difficulty,
        )

    def _rank_candidates(
        self,
        candidates: List[SkillNode],
        user_state: UserSkillGraphState,
    ) -> SkillNode:
        """
        Urgency score = (1 - p_mastery) * (1 + len(descendants))
        This prioritises:
          - Skills closer to mastery (lower p_mastery deficit = easier win)
          - Skills that unlock many downstream skills
        """
        def score(node: SkillNode) -> float:
            ms = user_state.mastery_states.get(node.skill_id)
            p_l = ms.p_mastery if ms else 0.0
            desc_count = len(self._graph.descendants(node.skill_id))
            return (1.0 - p_l) * (1.0 + desc_count)

        return max(candidates, key=score)

    def _pick_challenge(
        self,
        skill_id: str,
        completed: Set[str],
        difficulty: DifficultyLevel,
    ) -> Optional[str]:
        """
        First, try to find an incomplete challenge at the recommended difficulty.
        Fall back to easiest available incomplete challenge.
        """
        challenges = self._repo.by_skill(skill_id)
        incomplete = [ch for ch in challenges if ch.challenge_id not in completed]
        if not incomplete:
            return None

        # Difficulty match
        matched = [ch for ch in incomplete if ch.difficulty == difficulty]
        if matched:
            return matched[0].challenge_id

        # Fallback: easiest available
        order = [
            DifficultyLevel.BEGINNER,
            DifficultyLevel.INTERMEDIATE,
            DifficultyLevel.ADVANCED,
            DifficultyLevel.EXPERT,
        ]
        for lvl in order:
            for ch in incomplete:
                if ch.difficulty == lvl:
                    return ch.challenge_id

        return incomplete[0].challenge_id

    @staticmethod
    def _build_reason(
        skill: SkillNode,
        ms: SkillMasteryState,
        difficulty: DifficultyLevel,
    ) -> str:
        pct = int(ms.p_mastery * 100)
        return (
            f"'{skill.name}' skill'i için mevcut hakimiyet seviyeniz %{pct}. "
            f"Sizi en hızlı ilerletecek zorluk seviyesi: {difficulty.value}."
        )
