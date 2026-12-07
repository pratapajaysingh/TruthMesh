"""Graph endpoint for dependency visualization."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user, verification_user
from app.schemas.graph import GraphResponse, GraphNode, GraphEdge, GraphNodeType, GraphEdgeType
from app.schemas.base import ErrorResponse
from app.models.user import User
from app.models.report import Report
from app.models.claim import Claim
from app.models.evidence import Evidence
from app.models.source import Source

router = APIRouter(prefix="/api/v1", tags=["graph"])


@router.get(
    "/graph/{report_id}",
    response_model=GraphResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def get_report_graph(
    report_id: UUID,
    user: User = Depends(verification_user("verify:read")),
    db: AsyncSession = Depends(get_db),
):
    """
    Get dependency graph for a report.
    Nodes: claims and sources
    Edges: supports/contradicts/references
    """
    # Verify ownership
    result = await db.execute(
        select(Report).where(Report.id == report_id, Report.user_id == user.id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message": "Report not found"},
        )

    # Get claims with evidence and sources
    result = await db.execute(
        select(Claim)
        .options(
            selectinload(Claim.evidence).selectinload(Evidence.source),
        )
        .where(Claim.report_id == report_id)
    )
    claims = result.scalars().all()

    # Build nodes and edges
    nodes = []
    edges = []
    seen_sources = set()

    # Claim nodes
    for claim in claims:
        nodes.append(GraphNode(
            id=f"claim_{claim.id}",
            type=GraphNodeType.CLAIM,
            label=claim.claim_text[:100] + ("..." if len(claim.claim_text) > 100 else ""),
            data={
                "claim_id": str(claim.id),
                "claim_text": claim.claim_text,
                "category": claim.category,
                "status": claim.status,
                "page": claim.page,
            },
        ))

        # Evidence edges to sources
        for evidence in claim.evidence:
            source = evidence.source
            source_id = f"source_{source.id}"

            # Add source node if not seen
            if source_id not in seen_sources:
                nodes.append(GraphNode(
                    id=source_id,
                    type=GraphNodeType.SOURCE,
                    label=source.title or source.doi or source.canonical_url or "Unknown Source",
                    data={
                        "source_id": str(source.id),
                        "doi": source.doi,
                        "url": source.canonical_url,
                        "authors": source.authors,
                        "published_at": source.published_at.isoformat() if source.published_at else None,
                    },
                ))
                seen_sources.add(source_id)

            # Add edge
            edge_type = {
                "supports": GraphEdgeType.SUPPORTS,
                "contradicts": GraphEdgeType.CONTRADICTS,
                "insufficient": GraphEdgeType.REFERENCES,
            }.get(evidence.rel_type, GraphEdgeType.REFERENCES)

            edges.append(GraphEdge(
                id=f"edge_{evidence.id}",
                source=source_id,
                target=f"claim_{claim.id}",
                type=edge_type,
                data={
                    "evidence_id": str(evidence.id),
                    "excerpt": evidence.excerpt,
                    "limitations": evidence.limitations,
                },
            ))

    return GraphResponse(
        report_id=report_id,
        nodes=nodes,
        edges=edges,
    )
