from __future__ import annotations
"""TestResult model."""
import uuid
import sqlalchemy as sa
from enum import Enum as PyEnum
from sqlalchemy import String, Text, ForeignKey, Enum, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship as orm_relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class TestType(str, PyEnum):
    CITATION = "citation"
    NUMERICAL = "numerical"
    EVIDENCE = "evidence"
    CAUSAL = "causal"
    DEDUPLICATION = "deduplication"


class TestStatus(str, PyEnum):
    PASS = "pass"
    FAIL = "fail"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    NOT_APPLICABLE = "not_applicable"
    ERROR = "error"


class TestResult(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "test_results"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )

    test_type: Mapped[TestType] = mapped_column(Enum(TestType, values_callable=lambda e: [x.value for x in e], name="test_type_enum"), nullable=False)
    status: Mapped[TestStatus] = mapped_column(Enum(TestStatus, values_callable=lambda e: [x.value for x in e], name="test_status_enum"), nullable=False)

    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[dict] = mapped_column(sa.JSON, default=dict, nullable=False)
    evidence_ids: Mapped[list[str]] = mapped_column(sa.ARRAY(sa.String), default=list, nullable=False)

    claim = orm_relationship("Claim", back_populates="test_results")

    __table_args__ = (
        Index("ix_test_results_claim_type", "claim_id", "test_type"),
        Index("ix_test_results_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<TestResult(id={self.id}, claim_id={self.claim_id}, type={self.test_type}, status={self.status})>"
