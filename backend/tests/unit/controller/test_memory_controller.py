import pytest
from fastapi.testclient import TestClient
from app import api
from app.controller.memory_controller import router as memory_router

api.include_router(memory_router)
client = TestClient(api)


def test_memory_endpoints_exist():
    # Just verify routes are registered
    resp = client.get("/memory", params={"user_id": "test"})
    assert resp.status_code in (200, 500)

    resp = client.get("/memory/search", params={"q": "hello", "user_id": "test"})
    assert resp.status_code in (200, 500)


def test_health_exists():
    resp = client.get("/health")
    assert resp.status_code == 200
