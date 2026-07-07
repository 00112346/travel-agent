"""Tests for API endpoints using httpx.AsyncClient."""

from __future__ import annotations

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.fixture
def transport():
    return ASGITransport(app=app)


@pytest.fixture
async def client(transport):
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Health check endpoint should return OK."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_chat_endpoint(client: AsyncClient):
    """Chat endpoint should accept messages and return a response."""
    response = await client.post("/api/chat", json={
        "message": "帮我规划一个北京3天的行程",
    })
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "message" in data
    assert "stage" in data


@pytest.mark.asyncio
async def test_chat_with_session_id(client: AsyncClient):
    """Chat should maintain session context."""
    # First message
    resp1 = await client.post("/api/chat", json={
        "message": "推荐北京好吃的",
        "session_id": "test_session_1",
    })
    assert resp1.status_code == 200

    # Second message in same session
    resp2 = await client.post("/api/chat", json={
        "message": "预算2000元",
        "session_id": "test_session_1",
    })
    assert resp2.status_code == 200


@pytest.mark.asyncio
async def test_chat_empty_message(client: AsyncClient):
    """Empty message should be rejected."""
    response = await client.post("/api/chat", json={
        "message": "",
    })
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_chat_long_message(client: AsyncClient):
    """Very long message should be rejected."""
    response = await client.post("/api/chat", json={
        "message": "a" * 2001,
    })
    assert response.status_code == 422
