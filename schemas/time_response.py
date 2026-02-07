from pydantic import BaseModel, Field
from typing import Literal


class TimeResponse(BaseModel):
    utc: str = Field(..., description="UTC time in ISO-8601 format")
    server_time: str = Field(..., description="Server local time in ISO-8601 format")
    timezone: str = Field(..., description="Server timezone name")
    request_id: str = Field(..., description="X-Request-ID UUID4")
