from __future__ import annotations
"""Claim model."""
import uuid
from enum import Enum as PyEnum
from sqlalchemy import String, Text, ForeignKey, Enum, Integer, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class ClaimCategory(str, PyEnum):
    FACTUAL = "factual"
    NUMERICAL = "numerical"
    CAUSAL = "causal"
    CITATION = "citation"


class ClaimStatus(str, PyEnum):
    PASS = "pass"
    FAIL = "fail"
    REVIEW = "review"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class Claim(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "claims"

    report_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True
    )

    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[ClaimCategory] = mapped_column(Enum(ClaimCategory, values_callable=lambda e: [x.value for x in e], name="claim_category_enum"), nullable=False)

    page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    span_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    span_end: Mapped[int | None] = mapped_column(Integer, nullable=True)

    status: Mapped[ClaimStatus] = mapped_column(
        Enum(ClaimStatus, values_callable=lambda e: [x.value for x in e], name="claim_status_enum"),
        default=ClaimStatus.INSUFFICIENT_EVIDENCE,
        nullable=False,
    )

    report: Mapped["Report"] = relationship("Report", back_populates="claims")
    evidence: Mapped[list["Evidence"]] = relationship("Evidence", back_populates="claim", cascade="all, delete-orphan")
    test_results: Mapped[list["TestResult"]] = relationship("TestResult", back_populates="claim", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_claims_report_status", "report_id", "status"),
        Index("ix_claims_report_category", "report_id", "category"),
    )

    def __repr__(self) -> str:
        return f"<Claim(id={self.id}, report_id={self.report_id}, category={self.category}, status={self.status})>"
