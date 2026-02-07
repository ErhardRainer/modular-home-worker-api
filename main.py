import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import logging
import uuid

import redis.asyncio as aioredis

from modules.system.time import router as time_router
from schemas.error_response import ErrorResponse

app = FastAPI(title="Modular Home Worker — System", version="0.1.0")
logger = logging.getLogger("uvicorn.access")


@app.on_event("startup")
async def startup_event():
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    try:
        app.state.redis = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
    except Exception:
        app.state.redis = None


@app.on_event("shutdown")
async def shutdown_event():
    r = getattr(app.state, "redis", None)
    if r is not None:
        try:
            await r.close()
            await r.wait_closed()
        except Exception:
            pass


# Middleware: Ensure X-Request-ID exists (or create one). Validate UUID4 if provided.
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID")
    if request_id:
        try:
            uuid.UUID(request_id, version=4)
        except ValueError:
            # Standardized error response matching manifest's ErrorContract
            content = {
                "status": "error",
                "error_code": "INVALID_REQUEST_ID",
                "message": "X-Request-ID must be a valid UUID4",
                "request_id": request_id,
            }
            return JSONResponse(status_code=400, content=content)
    else:
        request_id = str(uuid.uuid4())

    # expose to other middlewares/handlers
    request.state.request_id = request_id

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


# Rate-limiter middleware (Redis-based, per X-API-Key)
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    r = getattr(request.app.state, "redis", None)
    if r is None:
        # no redis configured, skip limiting
        return await call_next(request)

    api_key = request.headers.get("X-API-Key", "anonymous")

    # determine category by route tags
    route = request.scope.get("route")
    tags = getattr(route, "tags", []) or []
    if "ai" in tags:
        limit = 10
        key_suffix = "ai"
    else:
        limit = 60
        key_suffix = "default"

    period = 60  # seconds window
    key = f"rate:{api_key}:{key_suffix}"

    try:
        current = await r.incr(key)
        if current == 1:
            await r.expire(key, period)
        if current > limit:
            ttl = await r.ttl(key)
            retry_after = ttl if ttl and ttl > 0 else period
            request_id = getattr(request.state, "request_id", "")
            content = {
                "status": "error",
                "error_code": "RATE_LIMITED",
                "message": "Rate limit exceeded",
                "request_id": request_id,
            }
            headers = {"Retry-After": str(retry_after), "X-Request-ID": request_id}
            return JSONResponse(status_code=429, content=content, headers=headers)
    except Exception:
        # On Redis errors, fail-open (allow requests)
        return await call_next(request)

    return await call_next(request)


# Global HTTP exception handler to return manifest-compliant error objects
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    request_id = getattr(request.state, "request_id", "")
    content = {
        "status": "error",
        "error_code": "HTTP_ERROR",
        "message": exc.detail,
        "request_id": request_id,
    }
    return JSONResponse(status_code=exc.status_code, content=content)


# Register routers under /api/v1 as required by manifest
app.include_router(time_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
