from __future__ import annotations
import os
import asyncio
from typing import Any, Dict, List, Optional
from loguru import logger
from app.component.environment import env

# Lazy import to avoid hard dependency at startup
_mem0_async_client = None
_client_singleton: "EigentMemoryClient" | None = None


class EigentMemoryClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        host: Optional[str] = None,
        org_id: Optional[str] = None,
        project_id: Optional[str] = None,
    ) -> None:
        global _mem0_async_client
        self.api_key = api_key or env("MEM0_API_KEY")
        self.host = host or env("MEM0_BASE_URL", "https://api.mem0.ai")
        self.org_id = org_id or env("MEM0_ORG_ID")
        self.project_id = project_id or env("MEM0_PROJECT_ID")
        self.enabled = bool(self.api_key)
        if not self.enabled:
            logger.warning("MEM0_API_KEY not set — memory layer disabled")
            return

        # Optional telemetry and local dir hints
        if env("MEM0_TELEMETRY") is not None:
            os.environ["MEM0_TELEMETRY"] = str(env("MEM0_TELEMETRY"))
        if env("MEM0_DIR") is not None:
            os.environ["MEM0_DIR"] = str(env("MEM0_DIR"))

        try:
            from mem0.client.main import AsyncMemoryClient  # type: ignore
        except Exception as e:
            logger.error(f"Failed to import mem0 AsyncMemoryClient: {e}")
            self.enabled = False
            return

        _mem0_async_client = AsyncMemoryClient(
            api_key=self.api_key,
            host=self.host,
            org_id=self.org_id,
            project_id=self.project_id,
        )
        logger.info("EigentMemoryClient initialized (Mem0)")

    # High-level helpers -----------------------------------------------------
    async def add_memory(
        self,
        messages: List[Dict[str, str]],
        user_id: str,
        agent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled"}
        payload = {"user_id": user_id, "agent_id": agent_id, "metadata": metadata, **kwargs}
        return await _mem0_async_client.add(messages, **payload)

    async def search_memory(
        self,
        query: str,
        user_id: str,
        limit: int = 5,
        threshold: Optional[float] = None,
        filters: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> List[Dict[str, Any]]:
        if not self.enabled:
            return []
        params: Dict[str, Any] = {"user_id": user_id, "top_k": limit}
        if threshold is not None:
            params["threshold"] = threshold
        if filters is not None:
            params["filters"] = filters
        params.update(kwargs)
        return await _mem0_async_client.search(query, version="v2", **params)

    async def get_all_memories(
        self, user_id: str, agent_id: Optional[str] = None, filters: Optional[Dict[str, Any]] = None, **kwargs
    ) -> List[Dict[str, Any]]:
        if not self.enabled:
            return []
        params: Dict[str, Any] = {"user_id": user_id}
        if agent_id:
            params["agent_id"] = agent_id
        if filters is not None:
            params["filters"] = filters
        params.update(kwargs)
        return await _mem0_async_client.get_all(version="v2", **params)

    async def update_memory(self, memory_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled"}
        return await _mem0_async_client.update(memory_id, text=data.get("text"), metadata=data.get("metadata"))

    async def delete_memory(self, memory_id: str) -> Dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled"}
        return await _mem0_async_client.delete(memory_id)

    async def get_history(self, memory_id: str) -> List[Dict[str, Any]]:
        if not self.enabled:
            return []
        return await _mem0_async_client.history(memory_id)


def get_memory_client() -> EigentMemoryClient | None:
    global _client_singleton
    if _client_singleton is None:
        client = EigentMemoryClient()
        _client_singleton = client if client.enabled else None
    return _client_singleton
