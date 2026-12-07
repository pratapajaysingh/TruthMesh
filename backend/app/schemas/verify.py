"""Verification request/response schemas."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from enum import Enum


class CheckType(str, Enum):
    CITATION = "citation"
    NUMERICAL = "numerical"
    EVIDENCE = "evidence"
    CAUSAL = "causal"
    DEDUPLICATION = "deduplication"


class VerifyRequest(BaseModel):
    """Request to verify text content."""
    model_config = ConfigDict(extra="forbid")

    content: str = Field(..., min_length=1, max_length=500_000, description="Text content to verify")
    policy: str = Field(default="academic", description="Verification policy")
    checks: list[CheckType] = Field(
        default=[CheckType.CITATION, CheckType.NUMERICAL, CheckType.EVIDENCE, CheckType.CAUSAL],
        description="List of checks to run", min_length=1,
    )


class VerifyResponse(BaseModel):
    """Response for text verification - returns job ID."""
    model_config = ConfigDict(extra="forbid")

    job_id: UUID = Field(..., description="Job ID for polling")
    report_id: UUID = Field(..., description="Report ID")
    status: Literal["queued"] = Field(..., description="Initial job status")


class VerifyPDFResponse(BaseModel):
    """Response for PDF verification - returns job ID."""
    model_config = ConfigDict(extra="forbid")

    job_id: UUID = Field(..., description="Job ID for polling")
    report_id: UUID = Field(..., description="Report ID")
    status: Literal["queued"] = Field(..., description="Initial job status")
