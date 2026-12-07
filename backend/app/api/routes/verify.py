"""Verification endpoints."""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user, verification_user
from app.schemas.verify import VerifyRequest, VerifyResponse, VerifyPDFResponse, CheckType
from app.schemas.base import ErrorResponse
from app.models.user import User
from app.models.report import Report
from app.models.job import Job, JobStatus, JobStage
from app.services.ingestion import ingest_text, ingest_pdf

router = APIRouter(prefix="/api/v1", tags=["verification"])


@router.post(
    "/verify",
    response_model=VerifyResponse,
    status_code=status.HTTP_202_ACCEPTED,
    responses={
        401: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def verify_text(
    request: VerifyRequest,
    user: User = Depends(verification_user("verify:write")),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit text for verification.
    Returns job_id and report_id for polling.
    """
    # Validate content length
    if len(request.content) > 500_000:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"code": "CONTENT_TOO_LARGE", "message": "Content exceeds 500,000 characters"},
        )

    # Create report
    report = Report(
        user_id=user.id,
        content=request.content,
        policy=request.policy,
        version=1,
    )
    db.add(report)
    await db.flush()  # Get report ID

    # Create job
    job = Job(
        report_id=report.id,
        status=JobStatus.QUEUED,
        stage=JobStage.INGESTING,
        checks=request.checks,
    )
    db.add(job)
    await db.commit()

    return VerifyResponse(
        job_id=job.id,
        report_id=report.id,
        status="queued",
    )


@router.post(
    "/verify/pdf",
    response_model=VerifyPDFResponse,
    status_code=status.HTTP_202_ACCEPTED,
    responses={
        401: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def verify_pdf(
    file: UploadFile = File(...),
    policy: str = Form(default="academic"),
    checks: str = Form(default="citation,numerical,evidence,causal"),
    user: User = Depends(verification_user("verify:write")),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload PDF for verification.
    Returns job_id and report_id for polling.
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith("application/pdf"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={"code": "INVALID_FILE_TYPE", "message": "File must be a PDF"},
        )

    # Read file content
    content = await file.read()

    # Validate file size (10 MB)
    max_size = 10 * 1024 * 1024
    if len(content) > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"code": "FILE_TOO_LARGE", "message": f"File exceeds {max_size / (1024*1024)} MB limit"},
        )

    # Parse checks
    check_list = [c.strip() for c in checks.split(",") if c.strip()]

    if not check_list or any(c not in {x.value for x in CheckType} for c in check_list):
        raise HTTPException(422, "Invalid verification checks")

    # Ingest PDF (extract text, create report)
    try:
        report, extracted_text = await ingest_pdf(content, user.id, policy, db)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"code": "PDF_PROCESSING_FAILED", "message": str(e)},
        )

    # Create job
    job = Job(
        report_id=report.id,
        status=JobStatus.QUEUED,
        stage=JobStage.INGESTING,
        checks=check_list,
    )
    db.add(job)
    await db.commit()

    return VerifyPDFResponse(
        job_id=job.id,
        report_id=report.id,
        status="queued",
    )