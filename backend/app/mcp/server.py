from __future__ import annotations
from typing import Any, Dict, List
from fastapi import APIRouter, FastAPI, Header, HTTPException
from mcp.server.fastmcp import FastMCP
from mcp.server.sse import SseServerTransport
from app.service.memory_service import memory_service
from app.service.task import get_task_lock, ActionImproveData, Action
from app.component.environment import env

mcp_server = FastMCP(
    "eigent-mcp",
    prompt="Eigent Orchestration and Memory MCP server",
)


@mcp_server.tool()
async def eigent_memory_search(q: str, user_id: str, k: int = 5) -> List[Dict[str, Any]]:
    return await memory_service.search(q, user_id=user_id, limit=k)


@mcp_server.tool()
async def eigent_memory_add(messages: List[Dict[str, str]], user_id: str, agent_id: str | None = None, metadata: Dict[str, Any] | None = None) -> Dict[str, Any]:
    return await memory_service.add(messages, user_id=user_id, agent_id=agent_id, metadata=metadata)


@mcp_server.tool()
async def eigent_chat(session_id: str, message: str) -> Dict[str, Any]:
    try:
        task_lock = get_task_lock(session_id)
        await task_lock.put_queue(ActionImproveData(data=message))
        return {"status": "queued"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@mcp_server.tool()
async def eigent_start_workflow(kind: str, inputs: Dict[str, Any]) -> Dict[str, Any]:
    # Placeholder that simply acknowledges. Workflow routing is handled via chat APIs.
    return {"status": "accepted", "type": kind, "inputs": inputs}


# Build transport app
_transport_app = SseServerTransport.as_fastapi(mcp_server)
router = APIRouter()


@router.get("/mcp/health")
async def mcp_health():
    return {"status": "ok", "name": "eigent-mcp"}


def mount_mcp(api: FastAPI):
    token = env("EIGENT_MCP_TOKEN")

    if token:
        @api.middleware("http")
        async def _auth_middleware(request, call_next):
            path = request.url.path
            if path.startswith("/mcp"):
                auth = request.headers.get("authorization") or request.headers.get("Authorization")
                if not auth or not auth.startswith("Bearer ") or auth.split(" ", 1)[1] != token:
                    raise HTTPException(status_code=401, detail="Unauthorized")
            return await call_next(request)

    api.mount("/mcp", _transport_app)
    api.include_router(router)
