"""
Database persistence layer for the Skill Graph System.
=======================================================
Stores user mastery states and attempt history in the same
PostgreSQL instance used by the rest of the platform.

Table strategy:
  `sg_skill_mastery`  — one row per (user_id, skill_id); UPSERT on update.
  `sg_attempts`       — append-only attempt log; never updated.
  `sg_user_state`     — lightweight aggregate (completed challenges, XP, unlock list)
                        stored as JSONB for schema flexibility.

All functions follow the same generator-based connection pattern
used in the existing `database.py` to stay consistent with the
pool management strategy already in place.

Integration note: call `init_skill_graph_tables()` inside `database.init_db()`
when the system is ready to go live. Until then, it is NOT called anywhere.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

from psycopg2 import extras

from .models import (
    AttemptResult,
    MasteryStatus,
    SkillMasteryState,
    UserSkillGraphState,
)

log = logging.getLogger(__name__)

# ── DDL ──────────────────────────────────────────────────────────────

_DDL = """
CREATE TABLE IF NOT EXISTS sg_skill_mastery (
    id            SERIAL PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id      TEXT    NOT NULL,
    p_mastery     REAL    NOT NULL DEFAULT 0.0,
    p_transit     REAL    NOT NULL DEFAULT 0.30,
    p_slip        REAL    NOT NULL DEFAULT 0.10,
    p_guess       REAL    NOT NULL DEFAULT 0.20,
    attempts      INTEGER NOT NULL DEFAULT 0,
    correct       INTEGER NOT NULL DEFAULT 0,
    mastery_status TEXT   NOT NULL DEFAULT 'not_started',
    last_updated  TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, skill_id)
);
CREATE INDEX IF NOT EXISTS idx_sg_mastery_user ON sg_skill_mastery(user_id);

CREATE TABLE IF NOT EXISTS sg_attempts (
    id               SERIAL PRIMARY KEY,
    attempt_id       TEXT NOT NULL UNIQUE,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    challenge_id     TEXT NOT NULL,
    skill_id         TEXT NOT NULL,
    started_at       TIMESTAMP WITH TIME ZONE,
    submitted_at     TIMESTAMP WITH TIME ZONE,
    passed           BOOLEAN NOT NULL DEFAULT FALSE,
    score            INTEGER NOT NULL DEFAULT 0,
    hints_used       INTEGER NOT NULL DEFAULT 0,
    time_taken_sec   INTEGER,
    error_message    TEXT
);
CREATE INDEX IF NOT EXISTS idx_sg_attempts_user ON sg_attempts(user_id);
CREATE INDEX IF NOT EXISTS idx_sg_attempts_skill ON sg_attempts(skill_id);

CREATE TABLE IF NOT EXISTS sg_user_state (
    user_id              INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    unlocked_skills      JSONB NOT NULL DEFAULT '[]'::jsonb,
    completed_challenges JSONB NOT NULL DEFAULT '[]'::jsonb,
    xp_total             INTEGER NOT NULL DEFAULT 0,
    last_active          TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
"""


def init_skill_graph_tables(conn) -> None:
    """
    Create all skill graph tables.
    Call this from database.init_db() when ready to activate the system.
    """
    try:
        with conn.cursor() as cur:
            cur.execute(_DDL)
        conn.commit()
        log.info("Skill Graph tables initialised successfully.")
    except Exception as exc:
        conn.rollback()
        log.error("Failed to initialise skill graph tables: %s", exc)
        raise


# ── Mastery State CRUD ────────────────────────────────────────────────

def load_mastery_state(
    conn,
    user_id: int,
    skill_id: str,
) -> Optional[SkillMasteryState]:
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute(
            """
            SELECT * FROM sg_skill_mastery
            WHERE user_id = %s AND skill_id = %s
            """,
            (user_id, skill_id),
        )
        row = cur.fetchone()
    if not row:
        return None
    return _row_to_mastery(row, user_id)


def load_all_mastery_states(
    conn,
    user_id: int,
) -> Dict[str, SkillMasteryState]:
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute(
            "SELECT * FROM sg_skill_mastery WHERE user_id = %s",
            (user_id,),
        )
        rows = cur.fetchall()
    return {row["skill_id"]: _row_to_mastery(row, user_id) for row in rows}


def save_mastery_state(conn, user_id: int, state: SkillMasteryState) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO sg_skill_mastery
                (user_id, skill_id, p_mastery, p_transit, p_slip, p_guess,
                 attempts, correct, mastery_status, last_updated)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (user_id, skill_id) DO UPDATE SET
                p_mastery      = EXCLUDED.p_mastery,
                p_transit      = EXCLUDED.p_transit,
                p_slip         = EXCLUDED.p_slip,
                p_guess        = EXCLUDED.p_guess,
                attempts       = EXCLUDED.attempts,
                correct        = EXCLUDED.correct,
                mastery_status = EXCLUDED.mastery_status,
                last_updated   = EXCLUDED.last_updated
            """,
            (
                user_id,
                state.skill_id,
                state.p_mastery,
                state.p_transit,
                state.p_slip,
                state.p_guess,
                state.attempts_count,
                state.correct_count,
                state.mastery_status.value,
                state.last_updated,
            ),
        )
    conn.commit()


# ── Attempt Log ───────────────────────────────────────────────────────

def save_attempt(conn, user_id: int, attempt: AttemptResult) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO sg_attempts
                (attempt_id, user_id, challenge_id, skill_id,
                 started_at, submitted_at, passed, score,
                 hints_used, time_taken_sec, error_message)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (attempt_id) DO NOTHING
            """,
            (
                attempt.attempt_id,
                user_id,
                attempt.challenge_id,
                attempt.skill_id,
                attempt.started_at,
                attempt.submitted_at or datetime.utcnow(),
                attempt.passed,
                attempt.score,
                attempt.hints_used,
                attempt.time_taken_sec,
                attempt.error_message,
            ),
        )
    conn.commit()


def load_attempts(
    conn,
    user_id: int,
    skill_id: Optional[str] = None,
    limit: int = 100,
) -> List[AttemptResult]:
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        if skill_id:
            cur.execute(
                """
                SELECT * FROM sg_attempts
                WHERE user_id = %s AND skill_id = %s
                ORDER BY submitted_at DESC LIMIT %s
                """,
                (user_id, skill_id, limit),
            )
        else:
            cur.execute(
                """
                SELECT * FROM sg_attempts
                WHERE user_id = %s
                ORDER BY submitted_at DESC LIMIT %s
                """,
                (user_id, limit),
            )
        rows = cur.fetchall()
    return [_row_to_attempt(row, str(user_id)) for row in rows]


# ── User Aggregate State ──────────────────────────────────────────────

def load_user_graph_state(conn, user_id: int) -> Optional[UserSkillGraphState]:
    mastery_map = load_all_mastery_states(conn, user_id)
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute(
            "SELECT * FROM sg_user_state WHERE user_id = %s",
            (user_id,),
        )
        row = cur.fetchone()
    if not row:
        return UserSkillGraphState(
            user_id=str(user_id),
            mastery_states=mastery_map,
        )
    return UserSkillGraphState(
        user_id=str(user_id),
        mastery_states=mastery_map,
        unlocked_skills=row["unlocked_skills"] or [],
        completed_challenges=row["completed_challenges"] or [],
        xp_total=row["xp_total"] or 0,
        last_active=row["last_active"] or datetime.utcnow(),
    )


def save_user_graph_state(conn, user_id: int, state: UserSkillGraphState) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO sg_user_state
                (user_id, unlocked_skills, completed_challenges, xp_total, last_active)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (user_id) DO UPDATE SET
                unlocked_skills      = EXCLUDED.unlocked_skills,
                completed_challenges = EXCLUDED.completed_challenges,
                xp_total             = EXCLUDED.xp_total,
                last_active          = EXCLUDED.last_active
            """,
            (
                user_id,
                json.dumps(state.unlocked_skills),
                json.dumps(state.completed_challenges),
                state.xp_total,
                state.last_active,
            ),
        )
    conn.commit()


# ── Row mappers ───────────────────────────────────────────────────────

def _row_to_mastery(row: dict, user_id: int) -> SkillMasteryState:
    return SkillMasteryState(
        user_id=str(user_id),
        skill_id=row["skill_id"],
        p_mastery=row["p_mastery"],
        p_transit=row["p_transit"],
        p_slip=row["p_slip"],
        p_guess=row["p_guess"],
        attempts_count=row["attempts"],
        correct_count=row["correct"],
        mastery_status=MasteryStatus(row["mastery_status"]),
        last_updated=row["last_updated"],
    )


def _row_to_attempt(row: dict, user_id: str) -> AttemptResult:
    return AttemptResult(
        attempt_id=row["attempt_id"],
        challenge_id=row["challenge_id"],
        skill_id=row["skill_id"],
        user_id=user_id,
        started_at=row["started_at"],
        submitted_at=row["submitted_at"],
        passed=row["passed"],
        score=row["score"],
        hints_used=row["hints_used"],
        time_taken_sec=row["time_taken_sec"],
        error_message=row["error_message"],
    )
