import pytest
from httpx import AsyncClient

import fakeredis

from main import app


@pytest.mark.asyncio
async def test_rate_limit_default_exceeded():
    # use fake redis
    fake_redis = fakeredis.FakeRedis()
    app.state.redis = fake_redis

    headers = {"X-API-Key": "testkey"}
    async with AsyncClient(app=app, base_url="http://test", headers=headers) as ac:
        # default limit is 60
        for i in range(60):
            r = await ac.get("/api/v1/time")
            assert r.status_code == 200
        r = await ac.get("/api/v1/time")

    assert r.status_code == 429
    assert r.json().get("error_code") == "RATE_LIMITED"
    assert "Retry-After" in r.headers


@pytest.mark.asyncio
async def test_rate_limit_ai_override():
    # create a temporary ai-tagged route
    @app.get("/api/v1/ai/test", tags=["ai"])
    async def ai_test():
        return {"ok": True}

    fake_redis = fakeredis.FakeRedis()
    app.state.redis = fake_redis

    headers = {"X-API-Key": "ai_key"}
    async with AsyncClient(app=app, base_url="http://test", headers=headers) as ac:
        for i in range(10):
            r = await ac.get("/api/v1/ai/test")
            assert r.status_code == 200
        r = await ac.get("/api/v1/ai/test")

    assert r.status_code == 429
    assert r.json().get("error_code") == "RATE_LIMITED"
    assert "Retry-After" in r.headers
