"""
Skill Graph Service Layer.
==========================
Orchestrates business logic for the Skill Graph System.
"""

import logging
from typing import List, Optional, Tuple

from .graph import SkillGraph
from .challenges import ChallengeRepository, ChallengeRunner, ChallengeResult
from .ml_layer import BKTEngine, RecommendationEngine
from .models import (
    AttemptResult,
    Challenge,
    RecommendationResponse,
    SkillGraphResponse,
    SkillNode,
    SubmitAttemptRequest,
    UserSkillGraphState,
)
from .persistence import (
    load_mastery_state,
    save_mastery_state,
    save_attempt,
    load_user_graph_state,
    save_user_graph_state,
)
from .seed_data import SKILL_NODES, SKILL_EDGES

log = logging.getLogger(__name__)

class SkillGraphService:
    def __init__(self):
        # In-memory singletons
        self.graph = SkillGraph()
        self.repo = ChallengeRepository()
        self.runner = ChallengeRunner()
        self.recommender = RecommendationEngine(self.graph, self.repo)
        
        # Load seed data
        self.graph.load_from_seed(SKILL_NODES, SKILL_EDGES)
        

    def get_full_graph(self, conn, user_id: Optional[int] = None) -> SkillGraphResponse:
        nodes = self.graph.get_all_nodes()
        edges = self.graph.get_all_edges()
        
        user_state = None
        if user_id:
            user_state = load_user_graph_state(conn, user_id)
                
        return SkillGraphResponse(
            nodes=nodes,
            edges=edges,
            user_state=user_state
        )

    def submit_attempt(self, conn, request: SubmitAttemptRequest) -> Tuple[ChallengeResult, UserSkillGraphState]:
        challenge = self.repo.get(request.challenge_id)
        if not challenge:
            raise ValueError(f"Challenge {request.challenge_id} not found.")

        # 1. Run validation
        result = self.runner.run(
            challenge,
            output=request.output,
            variables=request.variables,
            answer=request.answer,
            time_taken_sec=request.time_taken_sec,
            hints_used=request.hints_used
        )

        try:
            # 2. Update BKT state
            u_id = int(request.user_id)
            mastery = load_mastery_state(conn, u_id, challenge.skill_id)
            if not mastery:
                mastery = BKTEngine.default_state(request.user_id, challenge.skill_id)
            
            new_mastery = BKTEngine.update(mastery, result.correct)
            save_mastery_state(conn, u_id, new_mastery)

            # 3. Save attempt log
            attempt = AttemptResult(
                challenge_id=challenge.challenge_id,
                skill_id=challenge.skill_id,
                user_id=request.user_id,
                code_submitted=request.code,
                answer_submitted=request.answer,
                passed=result.passed,
                score=result.earned_points,
                hints_used=request.hints_used,
                time_taken_sec=request.time_taken_sec,
            )
            save_attempt(conn, u_id, attempt)

            # 4. Update aggregate user state
            user_state = load_user_graph_state(conn, u_id)
            if result.passed and challenge.challenge_id not in user_state.completed_challenges:
                user_state.completed_challenges.append(challenge.challenge_id)
            
            user_state.xp_total += result.earned_points
            
            # Recalculate unlocks based on graph
            mastered_ids = {
                sid for sid, ms in user_state.mastery_states.items() 
                if ms.mastery_status == "mastered"
            }
            # Simple unlock logic: if all prereqs met
            unlocked = [
                n.skill_id for n in self.graph.get_all_nodes()
                if set(n.prerequisites).issubset(mastered_ids)
            ]
            user_state.unlocked_skills = unlocked
            
            save_user_graph_state(conn, u_id, user_state)
            
            return result, user_state
        except Exception as e:
            log.error(f"Error submitting attempt: {e}")
            raise

    def get_recommendation(self, conn, user_id: int) -> RecommendationResponse:
        user_state = load_user_graph_state(conn, user_id)
        return self.recommender.recommend_next(user_state)
