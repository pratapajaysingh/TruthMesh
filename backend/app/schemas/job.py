"""Job status schemas."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from enum import Enum


class JobStage(str, Enum):
    """Job processing stage."""
    INGESTING = "ingesting"
    EXTRACTING_CLAIMS = "extracting_claims"
    ROUTING_CHECKS = "routing_checks"
    RUNNING_VALIDATORS = "running_validators"
    AGGREGATING = "aggregating"
    PERSISTING = "persisting"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStatus(str, Enum):
    """Job status."""
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# Type aliases for Literal types used in type hints
JobStageLiteral = Literal[
    "ingesting", "extracting_claims", "routing_checks", "running_validators",
    "aggregating", "persisting", "completed", "failed"
]
JobStatusLiteral = Literal["queued", "running", "completed", "failed"]


class JobStatusResponse(BaseModel):
    """Job status response for polling."""
    model_config = ConfigDict(extra="forbid")

    job_id: UUID = Field(..., description="Job ID")
    report_id: UUID = Field(..., description="Associated report ID")
    status: JobStatus = Field(..., description="Current job status")
    stage: JobStage = Field(..., description="Current processing stage")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    created_at: datetime = Field(..., description="Job creation time")
    started_at: Optional[datetime] = Field(default=None, description="Job start time")
    completed_at: Optional[datetime] = Field(default=None, description="Job completion time")
