import pytest
from httpx import AsyncClient
import uuid

from main import app


@pytest.mark.asyncio
async def test_get_time_no_request_id():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.get("/api/v1/time")

    assert r.status_code == 200
    data = r.json()
    assert "utc" in data and "server_time" in data and "request_id" in data
    assert r.headers.get("X-Request-ID") == data["request_id"]


@pytest.mark.asyncio
async def test_get_time_with_valid_request_id():
    req_id = str(uuid.uuid4())
    async with AsyncClient(app=app, base_url="http://test", headers={"X-Request-ID": req_id}) as ac:
        r = await ac.get("/api/v1/time")

    assert r.status_code == 200
    data = r.json()
    assert data["request_id"] == req_id
    assert r.headers.get("X-Request-ID") == req_id


@pytest.mark.asyncio
async def test_invalid_request_id_rejected():
    async with AsyncClient(app=app, base_url="http://test", headers={"X-Request-ID": "not-a-uuid"}) as ac:
        r = await ac.get("/api/v1/time")

    assert r.status_code == 400
    data = r.json()
    assert data.get("error_code") in ("INVALID_REQUEST_ID", "HTTP_ERROR") or "X-Request-ID must be a valid UUID4" in data.get("message", "")
