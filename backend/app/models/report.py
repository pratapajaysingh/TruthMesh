from __future__ import annotations
"""Report model."""
import uuid
from enum import Enum as PyEnum
from sqlalchemy import String, Text, ForeignKey, Enum, Integer, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class ReleaseStatus(str, PyEnum):
    PASS = "pass"
    REVIEW = "review"
    BLOCKED = "blocked"


class Report(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "reports"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    parent_report_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    content: Mapped[str] = mapped_column(Text, nullable=False)
    policy: Mapped[str] = mapped_column(String(50), default="academic", nullable=False)

    release_status: Mapped[ReleaseStatus] = mapped_column(
        Enum(ReleaseStatus, values_callable=lambda e: [x.value for x in e], name="release_status_enum"),
        default=ReleaseStatus.REVIEW,
        nullable=False,
    )

    user: Mapped["User"] = relationship("User", back_populates="reports")
    parent_report: Mapped["Report | None"] = relationship(
        "Report", remote_side="Report.id", back_populates="child_reports",
    )
    child_reports: Mapped[list["Report"]] = relationship("Report", back_populates="parent_report")
    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="report", cascade="all, delete-orphan")
    claims: Mapped[list["Claim"]] = relationship("Claim", back_populates="report", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_reports_user_created", "user_id", "created_at"),)

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, user_id={self.user_id}, version={self.version}, status={self.release_status})>"
