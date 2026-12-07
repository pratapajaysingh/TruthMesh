"""Report and claim schemas."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from enum import Enum


class ReleaseStatus(str, Enum):
    PASS = "pass"
    REVIEW = "review"
    BLOCKED = "blocked"


class ClaimCategory(str, Enum):
    FACTUAL = "factual"
    NUMERICAL = "numerical"
    CAUSAL = "causal"
    CITATION = "citation"


class ClaimStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    REVIEW = "review"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class TestType(str, Enum):
    CITATION = "citation"
    NUMERICAL = "numerical"
    EVIDENCE = "evidence"
    CAUSAL = "causal"
    DEDUPLICATION = "deduplication"


class TestStatus(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    NOT_APPLICABLE = "not_applicable"
    ERROR = "error"


class EvidenceRelationship(str, Enum):
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    INSUFFICIENT = "insufficient"


class TestResultResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    test_id: UUID
    test_type: TestType
    status: TestStatus
    rationale: str
    details: dict = Field(default_factory=dict)
    evidence_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    evidence_id: UUID
    source_id: UUID
    excerpt: str
    relationship: EvidenceRelationship
    limitations: Optional[str] = None


class ClaimResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    claim_id: UUID
    claim_text: str
    category: ClaimCategory
    page: Optional[int] = None
    span_start: Optional[int] = None
    span_end: Optional[int] = None
    status: ClaimStatus
    tests: list[TestResultResponse] = Field(default_factory=list)
    evidence: list[EvidenceResponse] = Field(default_factory=list)


class SourceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: UUID
    doi: Optional[str] = None
    canonical_url: Optional[str] = None
    title: Optional[str] = None
    authors: list[str] = Field(default_factory=list)
    published_at: Optional[datetime] = None


class ReportResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    report_id: UUID
    version: int
    content: str
    policy: str
    release_status: ReleaseStatus
    created_at: datetime
    updated_at: datetime
    claims: list[ClaimResponse] = Field(default_factory=list)
    sources: list[SourceResponse] = Field(default_factory=list)
    total_claims: int = 0
    passed_claims: int = 0
    failed_claims: int = 0
    review_claims: int = 0
