"""
Pydantic v2 domain models for the Skill Graph System.

Design decisions:
  - All IDs are plain strings (e.g. "python-basics") so they are
    human-readable in URLs and the graph seed file.
  - FloatIn01 is a constrained float for probabilities, avoiding
    scattered Annotated[float, Field(ge=0, le=1)] repetitions.
  - `ChallengeType` and `DifficultyLevel` are enums so the API
    returns stable, validated string values rather than raw ints.
  - `TestCase` keeps stdin/stdout separate from expected_variables
    so we can validate both "text output" and "Python variable state"
    challenges without ambiguity.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, model_validator
from typing import Annotated

# ── Constrained types ────────────────────────────────────────────────
FloatIn01 = Annotated[float, Field(ge=0.0, le=1.0)]


# ── Enumerations ─────────────────────────────────────────────────────

class DifficultyLevel(str, Enum):
    BEGINNER     = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED     = "advanced"
    EXPERT       = "expert"


class ChallengeType(str, Enum):
    CODING_TASK = "coding_task"   # write code from scratch
    QUIZ        = "quiz"          # multiple-choice / fill-in-the-blank
    PROJECT     = "project"       # multi-file deliverable
    BUG_FIX     = "bug_fix"       # find & fix broken code


class MasteryStatus(str, Enum):
    NOT_STARTED  = "not_started"
    IN_PROGRESS  = "in_progress"
    PRACTICED    = "practiced"    # P(mastery) ≥ 0.6
    MASTERED     = "mastered"     # P(mastery) ≥ 0.9


# ── Skill Graph Node ─────────────────────────────────────────────────

class SkillNode(BaseModel):
    """A single vertex in the Skill DAG."""
    skill_id:        str            = Field(..., description="Unique slug, e.g. 'numpy-arrays'")
    name:            str
    description:     str            = ""
    difficulty:      DifficultyLevel
    estimated_hours: float          = Field(..., gt=0, description="Estimated hours to master")
    topic_tags:      List[str]      = Field(default_factory=list)
    challenge_ids:   List[str]      = Field(default_factory=list, description="IDs of attached challenges")
    # Runtime-computed fields (not stored in seed; populated by graph engine)
    prerequisites:   List[str]      = Field(default_factory=list, description="Populated from edge list")
    unlocks:         List[str]      = Field(default_factory=list, description="Skills this node unlocks")

    model_config = {"populate_by_name": True}


class SkillEdge(BaseModel):
    """A directed prerequisite edge: `from_skill` must be mastered before `to_skill`."""
    from_skill: str = Field(..., description="Prerequisite skill_id")
    to_skill:   str = Field(..., description="Dependent skill_id")
    weight:     float = Field(default=1.0, ge=0.0, description="Importance of this prerequisite (0-1)")


# ── Challenge Domain ─────────────────────────────────────────────────

class TestCase(BaseModel):
    """A single test case for a coding / bug-fix challenge."""
    test_id:            str
    description:        str         = ""
    # For output-based validation
    stdin:              Optional[str] = None
    expected_stdout:    Optional[str] = None
    # For variable-state validation (used by Pyodide runner)
    expected_variables: Dict[str, Any] = Field(default_factory=dict)
    is_hidden:          bool        = False   # hidden from learner until graded
    points:             int         = Field(default=10, ge=1)


class Hint(BaseModel):
    """Progressive hints; reveal in order by index."""
    index:   int    = Field(..., ge=0)
    text:    str
    cost_xp: int    = Field(default=5, ge=0, description="XP penalty for revealing hint")


class QuizOption(BaseModel):
    option_id: str
    text:      str
    is_correct: bool = False


class Challenge(BaseModel):
    """
    A concrete learning exercise attached to one or more SkillNodes.

    `starter_code` is a Python snippet given to the learner as scaffolding.
    `solution_code` is used by the ML layer to compute expected outputs
    and is NEVER sent to the frontend.
    """
    challenge_id:   str
    skill_id:       str             = Field(..., description="Owning skill node")
    title:          str
    description:    str
    type:           ChallengeType
    difficulty:     DifficultyLevel
    time_limit_sec: Optional[int]   = Field(default=None, ge=30)
    max_attempts:   int             = Field(default=5, ge=1)
    points:         int             = Field(default=100, ge=1)
    # Coding / bug-fix
    starter_code:   Optional[str]   = None
    solution_code:  Optional[str]   = None   # server-side only
    test_cases:     List[TestCase]  = Field(default_factory=list)
    # Quiz
    quiz_options:   List[QuizOption] = Field(default_factory=list)
    correct_option_id: Optional[str] = None
    # Shared
    hints:          List[Hint]      = Field(default_factory=list)
    topic_tags:     List[str]       = Field(default_factory=list)
    order_in_skill: int             = Field(default=0, ge=0, description="Display order within the skill")

    @model_validator(mode="after")
    def validate_quiz_fields(self) -> "Challenge":
        if self.type == ChallengeType.QUIZ:
            if not self.quiz_options:
                raise ValueError("Quiz challenges must have at least one option.")
        return self


# ── User Progress Snapshots ──────────────────────────────────────────

class AttemptResult(BaseModel):
    """Records a single challenge attempt outcome."""
    attempt_id:    str             = Field(default_factory=lambda: __import__("uuid").uuid4().hex)
    challenge_id:  str
    skill_id:      str
    user_id:       str
    started_at:    datetime        = Field(default_factory=datetime.utcnow)
    submitted_at:  Optional[datetime] = None
    code_submitted: Optional[str] = None
    answer_submitted: Optional[str] = None  # for quiz
    passed:        bool            = False
    score:         int             = 0
    hints_used:    int             = 0
    time_taken_sec: Optional[int]  = None
    error_message: Optional[str]  = None


class SkillMasteryState(BaseModel):
    """
    BKT (Bayesian Knowledge Tracing) state for one (user, skill) pair.

    Four canonical BKT parameters:
      p_mastery : P(L_t)  — current probability of mastery
      p_transit : P(T)    — P(learn | not mastered)
      p_slip    : P(S)    — P(incorrect | mastered)
      p_guess   : P(G)    — P(correct | not mastered)
    """
    user_id:         str
    skill_id:        str
    p_mastery:       FloatIn01 = 0.0     # prior: unknown
    p_transit:       FloatIn01 = 0.30    # from BKT literature for CS skills
    p_slip:          FloatIn01 = 0.10
    p_guess:         FloatIn01 = 0.20
    attempts_count:  int       = 0
    correct_count:   int       = 0
    last_updated:    datetime  = Field(default_factory=datetime.utcnow)
    mastery_status:  MasteryStatus = MasteryStatus.NOT_STARTED

    @property
    def accuracy(self) -> float:
        return self.correct_count / self.attempts_count if self.attempts_count else 0.0


class UserSkillGraphState(BaseModel):
    """Aggregated view of a user's position in the skill graph."""
    user_id:         str
    mastery_states:  Dict[str, SkillMasteryState] = Field(default_factory=dict)
    unlocked_skills: List[str]                    = Field(default_factory=list)
    completed_challenges: List[str]               = Field(default_factory=list)
    xp_total:        int                          = 0
    last_active:     datetime                     = Field(default_factory=datetime.utcnow)

    def get_mastery(self, skill_id: str) -> Optional[SkillMasteryState]:
        return self.mastery_states.get(skill_id)


# ── API Request / Response Shapes ────────────────────────────────────

class SubmitAttemptRequest(BaseModel):
    user_id:       str
    challenge_id:  str
    code:          Optional[str] = None
    answer:        Optional[str] = None  # quiz answer
    output:        Optional[str] = None  # execution output from Pyodide
    variables:     Optional[Dict[str, Any]] = None
    time_taken_sec: Optional[int] = None
    hints_used:    int = 0


class RecommendationResponse(BaseModel):
    next_skill_id:       Optional[str]
    next_challenge_id:   Optional[str]
    reason:              str
    estimated_mastery:   FloatIn01
    suggested_difficulty: DifficultyLevel


class SkillGraphResponse(BaseModel):
    """Full graph payload for frontend DAG renderer."""
    nodes: List[SkillNode]
    edges: List[SkillEdge]
    user_state: Optional[UserSkillGraphState] = None
