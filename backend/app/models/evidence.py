from __future__ import annotations
"""Evidence model."""
import uuid
from enum import Enum as PyEnum
from sqlalchemy import String, Text, ForeignKey, Enum, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship as orm_relationship

from app.models.base import Base, UUIDMixin, TimestampMixin


class EvidenceRelationship(str, PyEnum):
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    INSUFFICIENT = "insufficient"


class Evidence(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "evidence"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("sources.id", ondelete="CASCADE"), nullable=False, index=True
    )

    excerpt: Mapped[str] = mapped_column(Text, nullable=False)
    rel_type: Mapped[EvidenceRelationship] = mapped_column(
        "relationship", Enum(EvidenceRelationship, values_callable=lambda e: [x.value for x in e], name="evidence_relationship_enum"), nullable=False
    )
    limitations: Mapped[str | None] = mapped_column(Text, nullable=True)

    claim = orm_relationship("Claim", back_populates="evidence")
    source = orm_relationship("Source", back_populates="evidence")

    __table_args__ = (
        Index("ix_evidence_claim_relationship", "claim_id", "relationship"),
        Index("ix_evidence_source_claim", "source_id", "claim_id"),
    )

    def __repr__(self) -> str:
        return f"<Evidence(id={self.id}, claim_id={self.claim_id}, relationship={self.rel_type})>"
