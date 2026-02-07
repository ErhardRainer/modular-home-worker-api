from pydantic import BaseModel, Field
from typing import Literal


class ErrorResponse(BaseModel):
    status: Literal["error"] = Field("error")
    error_code: str
    message: str
    request_id: str
