"""Auth schemas for API keys."""
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from enum import Enum


class APIKeyCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(..., min_length=1, max_length=100, description="Key name")
    description: Optional[str] = Field(default=None, max_length=500, description="Key description")
    scopes: list[str] = Field(default=["verify:read", "verify:write"], description="Key scopes")


class APIKeyResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key_id: UUID
    name: str
    description: Optional[str] = None
    scopes: list[str]
    prefix: str = Field(..., description="Key prefix for identification (e.g., tmsk_abc123)")
    plain_key: Optional[str] = Field(default=None, description="Plain key (only returned on creation)")
    created_at: datetime
    revoked_at: Optional[datetime] = None


class APIKeyListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    keys: list[APIKeyResponse]
