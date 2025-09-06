from __future__ import annotations
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.service.memory_service import memory_service

router = APIRouter(tags=["memory"])


class AddMemoryRequest(BaseModel):
    messages: List[Dict[str, str]]
    user_id: str
    agent_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@router.post("/memory/add")
async def add_memory(req: AddMemoryRequest):
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages required")
    return await memory_service.add(req.messages, user_id=req.user_id, agent_id=req.agent_id, metadata=req.metadata)


@router.get("/memory/search")
async def search_memory(
    q: str = Query(..., description="query"),
    user_id: str = Query(...),
    limit: int = Query(5, ge=1, le=50),
    threshold: Optional[float] = Query(None),
    filters: Optional[Dict[str, Any]] = None,
):
    return await memory_service.search(q, user_id=user_id, limit=limit, threshold=threshold, filters=filters)


@router.get("/memory")
async def list_memories(user_id: str, agent_id: Optional[str] = None):
    return await memory_service.list(user_id=user_id, agent_id=agent_id)


@router.delete("/memory/{memory_id}")
async def delete_memory(memory_id: str):
    return await memory_service.delete(memory_id)


@router.get("/memory/{memory_id}/history")
async def memory_history(memory_id: str):
    return await memory_service.history(memory_id)
