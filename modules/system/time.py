from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional
import datetime
import uuid

from schemas.time_response import TimeResponse

router = APIRouter(prefix="/time", tags=["system"])


def get_request_id(x_request_id: Optional[str] = Header(None)) -> str:
    """Dependency that validates or creates a request id. Validation mirrors middleware behavior."""
    if x_request_id:
        try:
            uuid.UUID(x_request_id, version=4)
        except ValueError:
            raise HTTPException(status_code=400, detail="X-Request-ID must be a valid UUID4")
        return x_request_id
    # Should normally be created by middleware; fallback here for tests
    return str(uuid.uuid4())


@router.get("/", response_model=TimeResponse)
async def get_time(request: Request, request_id: str = Depends(get_request_id)):
    """Return current server time in UTC and server local timezone.

    Path: GET /api/v1/time
    """
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    local = datetime.datetime.now().astimezone()

    tzname = local.tzname() if local.tzname() else str(local.tzinfo)

    return TimeResponse(
        utc=now_utc.isoformat(),
        server_time=local.isoformat(),
        timezone=tzname,
        request_id=request_id,
    )
