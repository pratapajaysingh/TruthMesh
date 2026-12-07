"""Job status endpoint."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user, verification_user
from app.schemas.job import JobStatusResponse
from app.schemas.base import ErrorResponse
from app.models.user import User
from app.models.job import Job

router = APIRouter(prefix="/api/v1", tags=["jobs"])


@router.get(
    "/jobs/{job_id}",
    response_model=JobStatusResponse,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def get_job_status(
    job_id: UUID,
    user: User = Depends(verification_user("verify:read")),
    db: AsyncSession = Depends(get_db),
):
    """
    Get job status for polling.
    Only returns job if user owns the associated report.
    """
    result = await db.execute(
        select(Job).where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "JOB_NOT_FOUND", "message": "Job not found"},
        )

    # Verify ownership via report
    from app.models.report import Report
    result = await db.execute(
        select(Report).where(Report.id == job.report_id, Report.user_id == user.id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Not authorized to access this job"},
        )

    return JobStatusResponse(
        job_id=job.id,
        report_id=job.report_id,
        status=job.status,
        stage=job.stage,
        error=job.error,
        created_at=job.created_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
    )