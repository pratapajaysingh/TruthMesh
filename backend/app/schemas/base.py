"""Base schemas and error handling."""
from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict


class ErrorDetail(BaseModel):
    """Standard error detail."""
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[dict[str, Any]] = Field(default=None, description="Additional error details")


class ErrorResponse(BaseModel):
    """Standard error response envelope."""
    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail


class SuccessResponse(BaseModel):
    """Standard success response envelope."""
    model_config = ConfigDict(extra="forbid")

    success: bool = True
    data: Any = None