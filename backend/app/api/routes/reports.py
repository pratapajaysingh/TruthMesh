"""Report retrieval endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user, verification_user
from app.schemas.report import ReportResponse, ClaimResponse
from app.schemas.base import ErrorResponse
from app.models.user import User
from app.models.report import Report
from app.models.claim import Claim
from app.models.test_result import TestResult
from app.models.evidence import Evidence
from app.models.source import Source

router = APIRouter(prefix="/api/v1", tags=["reports"])


@router.get(
    "/reports/{report_id}",
    response_model=ReportResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def get_report(
    report_id: UUID,
    user: User = Depends(verification_user("verify:read")),
    db: AsyncSession = Depends(get_db),
):
    """
    Get full report with claims, tests, and evidence.
    Only returns report if user owns it.
    """
    result = await db.execute(
        select(Report)
        .options(
            selectinload(Report.claims).selectinload(Claim.test_results),
            selectinload(Report.claims).selectinload(Claim.evidence).selectinload(Evidence.source),
        )
        .where(Report.id == report_id, Report.user_id == user.id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "REPORT_NOT_FOUND", "message": "Report not found"},
        )

    # Build response
    claims_response = []
    for claim in report.claims:
        tests_response = [
            {
                "test_id": tr.id,
                "test_type": tr.test_type,
                "status": tr.status,
                "rationale": tr.rationale,
                "details": tr.details,
                "evidence_ids": tr.evidence_ids,
                "created_at": tr.created_at,
            }
            for tr in claim.test_results
        ]

        evidence_response = [
            {
                "evidence_id": e.id,
                "source_id": e.source_id,
                "excerpt": e.excerpt,
                "relationship": e.rel_type,
                "limitations": e.limitations,
            }
            for e in claim.evidence
        ]

        claims_response.append(ClaimResponse(
            claim_id=claim.id,
            claim_text=claim.claim_text,
            category=claim.category,
            page=claim.page,
            span_start=claim.span_start,
            span_end=claim.span_end,
            status=claim.status,
            tests=tests_response,
            evidence=evidence_response,
        ))

    # Get sources
    sources_response = [
        {
            "source_id": s.id,
            "doi": s.doi,
            "canonical_url": s.canonical_url,
            "title": s.title,
            "authors": s.authors,
            "published_at": s.published_at,
        }
        for s in set(e.source for claim in report.claims for e in claim.evidence)
    ]

    # Count statuses
    total = len(claims_response)
    passed = sum(1 for c in claims_response if c.status == "pass")
    failed = sum(1 for c in claims_response if c.status == "fail")
    review = sum(1 for c in claims_response if c.status in ("review", "insufficient_evidence"))

    return ReportResponse(
        report_id=report.id,
        version=report.version,
        content=report.content,
        policy=report.policy,
        release_status=report.release_status,
        created_at=report.created_at,
        updated_at=report.updated_at,
        claims=claims_response,
        sources=sources_response,
        total_claims=total,
        passed_claims=passed,
        failed_claims=failed,
        review_claims=review,
    )


@router.get(
    "/claims/{claim_id}",
    response_model=ClaimResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def get_claim(
    claim_id: UUID,
    user: User = Depends(verification_user("verify:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get single claim with all details."""
    result = await db.execute(
        select(Claim)
        .join(Report)
        .options(
            selectinload(Claim.test_results),
            selectinload(Claim.evidence).selectinload(Evidence.source),
        )
        .where(Claim.id == claim_id, Report.user_id == user.id)
    )
    claim = result.scalar_one_or_none()

    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "CLAIM_NOT_FOUND", "message": "Claim not found"},
        )

    tests_response = [
        {
            "test_id": tr.id,
            "test_type": tr.test_type,
            "status": tr.status,
            "rationale": tr.rationale,
            "details": tr.details,
            "evidence_ids": tr.evidence_ids,
            "created_at": tr.created_at,
        }
        for tr in claim.test_results
    ]

    evidence_response = [
        {
            "evidence_id": e.id,
            "source_id": e.source_id,
            "excerpt": e.excerpt,
            "relationship": e.rel_type,
            "limitations": e.limitations,
        }
        for e in claim.evidence
    ]

    return ClaimResponse(
        claim_id=claim.id,
        claim_text=claim.claim_text,
        category=claim.category,
        page=claim.page,
        span_start=claim.span_start,
        span_end=claim.span_end,
        status=claim.status,
        tests=tests_response,
        evidence=evidence_response,
    )

@router.get('/reports', response_model=list[ReportResponse])
async def list_reports(user: User = Depends(verification_user("verify:read")), db: AsyncSession = Depends(get_db)):
    rows=(await db.execute(select(Report.id).where(Report.user_id==user.id).order_by(Report.created_at.desc()).limit(100))).scalars().all()
    return [await get_report(r,user,db) for r in rows]
