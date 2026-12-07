from __future__ import annotations
"""Job model."""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
import sqlalchemy as sa
from sqlalchemy import String, Text, ForeignKey, Enum, Index, ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class JobStatus(str, PyEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStage(str, PyEnum):
    INGESTING = "ingesting"
    EXTRACTING_CLAIMS = "extracting_claims"
    ROUTING_CHECKS = "routing_checks"
    RUNNING_VALIDATORS = "running_validators"
    AGGREGATING = "aggregating"
    PERSISTING = "persisting"
    COMPLETED = "completed"
    FAILED = "failed"


class Job(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "jobs"

    report_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus, values_callable=lambda e: [x.value for x in e], name="job_status_enum"),
        default=JobStatus.QUEUED,
        nullable=False,
        index=True,
    )
    stage: Mapped[JobStage] = mapped_column(
        Enum(JobStage, values_callable=lambda e: [x.value for x in e], name="job_stage_enum"),
        default=JobStage.INGESTING,
        nullable=False,
    )

    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    retry_count: Mapped[int] = mapped_column(default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(default=3, nullable=False)

    checks: Mapped[list[str]] = mapped_column(sa.ARRAY(sa.String), default=list, nullable=False)

    started_at: Mapped[datetime | None] = mapped_column(nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)

    report: Mapped["Report"] = relationship("Report", back_populates="jobs")

    __table_args__ = (
        Index("ix_jobs_report_status", "report_id", "status"),
        Index("ix_jobs_status_created", "status", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Job(id={self.id}, report_id={self.report_id}, status={self.status}, stage={self.stage})>"
