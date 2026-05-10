from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, List, Any
import json
import asyncio
import time

from auth import get_current_user_db, verify_token
from database import get_db_conn, User
from .service import InterviewService

router = APIRouter(tags=["Interview AI"])

# We'll need a way to pass the LLM client. For now, we'll assume it's injected 
# into the app state or use a placeholder that main.py will fill.
_interview_service: Any = None

def get_interview_service():
    global _interview_service
    return _interview_service

@router.get("/interview/library")
async def get_library(user=Depends(get_current_user_db)):
    # Allow if master OR if they have a trial left
    if user.subscription_plan != 'master' and (user.total_interviews or 0) >= 1:
        raise HTTPException(status_code=403, detail="Master subscription required")
    from .library import INTERVIEW_LIBRARY
    return INTERVIEW_LIBRARY

@router.post("/interview/complete")
async def complete_interview(user: User = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET total_interviews = total_interviews + 1 WHERE id = %s", (user.id,))
    
    return {"message": "Mülakat tamamlandı olarak işaretlendi."}

@router.get("/interview/debug")
async def debug_interview():
    return {"status": "ok", "message": "Interview router is reachable"}
