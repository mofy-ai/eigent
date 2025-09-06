from __future__ import annotations
import asyncio
import time
from typing import Any, Dict
from loguru import logger
from app.memory.mem0_client import get_memory_client


async def import_from_mem0_cloud(user_id: str, page_size: int = 500) -> Dict[str, Any]:
    client = get_memory_client()
    if not client:
        raise RuntimeError("Mem0 not configured")

    # Request export
    schema = "{""type"": ""all""}"
    export = await client._mem0_async_client.create_memory_export(schema, user_id=user_id)  # type: ignore
    export_id = export.get("id")
    logger.info(f"Created export id={export_id}")

    # Poll until ready (backoff)
    delay = 2.0
    for _ in range(20):
        data = await client._mem0_async_client.get_memory_export(user_id=user_id)  # type: ignore
        if data.get("status") == "ready":
            logger.info("Export ready")
            return data
        time.sleep(delay)
        delay = min(delay * 1.5, 15.0)
    raise TimeoutError("Export not ready")


if __name__ == "__main__":
    import sys
    user = sys.argv[1] if len(sys.argv) > 1 else "default"
    res = asyncio.run(import_from_mem0_cloud(user))
    print({"count": len(res.get("results", []))})
