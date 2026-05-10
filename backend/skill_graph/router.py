"""
FastAPI Router for Skill Graph System.
======================================
Provides endpoints for graph visualization, challenge submission,
and AI-driven recommendations.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from skill_graph.service import SkillGraphService
from skill_graph.models import (
    SubmitAttemptRequest,
    RecommendationResponse,
    SkillGraphResponse,
)
from database import get_db_conn, User
from auth import get_current_user_db

router = APIRouter(prefix="/skill-graph", tags=["Skill Graph"])

# Injected service instance
# Note: In a real app, use a proper dependency injection container
_service: Optional[SkillGraphService] = None

def get_service():
    global _service
    if _service is None:
        _service = SkillGraphService()
    return _service

def check_master_access(user: User = Depends(get_current_user_db)):
    if not user:
        raise HTTPException(status_code=401, detail="Lütfen giriş yapın.")
    
    if user.subscription_plan != 'master':
        raise HTTPException(
            status_code=403, 
            detail="Bu özellik sadece Master paket kullanıcılarına özeldir. Lütfen paketinizi yükseltin."
        )
    return user

@router.get("/graph", response_model=SkillGraphResponse)
async def get_graph(
    user: User = Depends(check_master_access),
    service: SkillGraphService = Depends(get_service),
    conn = Depends(get_db_conn)
):
    """Returns the full skill DAG with user's progress if authenticated."""
    user_id = user.id if user else None
    return service.get_full_graph(conn, user_id)

@router.post("/submit")
async def submit_challenge(
    request: SubmitAttemptRequest,
    user: User = Depends(get_current_user_db),
    service: SkillGraphService = Depends(get_service),
    conn = Depends(get_db_conn)
):
    """Submits a challenge solution, validates it, and updates BKT mastery."""
    from auth import check_and_reset_daily_limits
    check_and_reset_daily_limits(user, conn)
    
    limit = 1000 if user.subscription_plan == 'master' else 150
    if user.daily_ai_validations >= limit:
        raise HTTPException(status_code=403, detail=f"Adil kullanım kotasına (Günlük {limit} işlem) ulaştınız. Lütfen yarın tekrar deneyin.")
        
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET daily_ai_validations = daily_ai_validations + 1 WHERE id = %s", (user.id,))
        conn.commit()

    if str(user.id) != request.user_id:
        raise HTTPException(status_code=403, detail="Unauthorized user ID in request.")
    
    try:
        result, user_state = service.submit_attempt(conn, request)
        return {
            "result": result,
            "user_state": user_state
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"ERROR Submit: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during submission.")

@router.get("/recommend", response_model=RecommendationResponse)
async def get_recommendation(
    user: User = Depends(check_master_access),
    service: SkillGraphService = Depends(get_service),
    conn = Depends(get_db_conn)
):
    """Returns the next best skill and challenge based on adaptive ML logic."""
    return service.get_recommendation(conn, user.id)

@router.get("/init-db")
async def init_db_tables(
    user: User = Depends(get_current_user_db),
    conn = Depends(get_db_conn)
):
    """
    Emergency helper to initialize Skill Graph tables. 
    In production, this should be part of a migration.
    """
    from .persistence import init_skill_graph_tables
    init_skill_graph_tables(conn)
    return {"status": "Tables initialized"}
