from __future__ import annotations
from typing import Any, Dict, List, Optional
from app.memory.mem0_client import get_memory_client


class MemoryService:
    async def add(self, messages: List[Dict[str, str]], user_id: str, agent_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        client = get_memory_client()
        if not client:
            return {"status": "disabled"}
        return await client.add_memory(messages, user_id=user_id, agent_id=agent_id, metadata=metadata)

    async def search(self, q: str, user_id: str, limit: int = 5, threshold: Optional[float] = None, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        client = get_memory_client()
        if not client:
            return []
        return await client.search_memory(q, user_id=user_id, limit=limit, threshold=threshold, filters=filters)

    async def list(self, user_id: str, agent_id: Optional[str] = None, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        client = get_memory_client()
        if not client:
            return []
        return await client.get_all_memories(user_id=user_id, agent_id=agent_id, filters=filters)

    async def delete(self, memory_id: str) -> Dict[str, Any]:
        client = get_memory_client()
        if not client:
            return {"status": "disabled"}
        return await client.delete_memory(memory_id)

    async def history(self, memory_id: str) -> List[Dict[str, Any]]:
        client = get_memory_client()
        if not client:
            return []
        return await client.get_history(memory_id)


memory_service = MemoryService()
