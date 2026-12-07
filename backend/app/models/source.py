from __future__ import annotations
"""Source model."""
import uuid
import sqlalchemy as sa
from sqlalchemy import String, Text, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone

from app.models.base import Base, UUIDMixin, TimestampMixin


class Source(Base, UUIDMixin, TimestampMixin):
    """Source model - a cited/document source."""
    __tablename__ = "sources"

    # Identification
    doi: Mapped[str | None] = mapped_column(String(255), nullable=True)
    canonical_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Metadata
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    authors: Mapped[list[str]] = mapped_column(ARRAY(String), default=list, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    retrieved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Content hash for deduplication
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)

    # Relationships
    evidence: Mapped[list["Evidence"]] = relationship(
        "Evidence",
        back_populates="source",
        cascade="all, delete-orphan",
    )

    # Constraints
    __table_args__ = (
        Index("ix_sources_doi", "doi", unique=True),
        Index("ix_sources_canonical_url", "canonical_url", unique=True),
        Index("ix_sources_doi_retrieved", "doi", "retrieved_at"),
    )

    def __repr__(self) -> str:
        return f"<Source(id={self.id}, doi={self.doi}, title={self.title[:50] if self.title else None})>"
