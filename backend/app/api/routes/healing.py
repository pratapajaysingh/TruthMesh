from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import verification_user
from app.core.database import get_db
from app.models.user import User
from app.models.report import Report
from app.models.claim import Claim
from app.models.job import Job, JobStatus, JobStage
from app.schemas.healing import HealRequest
from app.schemas.verify import VerifyResponse
from app.services.healing import proposals, apply

router=APIRouter(prefix='/api/v1', tags=['healing'])

async def owned(db, user, report_id, lock=False):
    q=select(Report).where(Report.id==report_id, Report.user_id==user.id).options(selectinload(Report.claims).selectinload(Claim.test_results),selectinload(Report.jobs))
    if lock: q=q.with_for_update()
    report=(await db.execute(q)).scalar_one_or_none()
    if report is None: raise HTTPException(404,'Report not found')
    return report

def completed(report):
    if not report.jobs or any(j.status != JobStatus.COMPLETED for j in report.jobs):
        raise HTTPException(409,'Report must have a completed audit')

@router.get('/reports/{report_id}/corrections')
async def corrections(report_id: UUID,user: User=Depends(verification_user('verify:read')),db: AsyncSession=Depends(get_db)):
    report=await owned(db,user,report_id)
    completed(report)
    return {'report_id':report.id,'version':report.version,'corrections':proposals(report)}

@router.post('/reports/{report_id}/heal',response_model=VerifyResponse,status_code=202)
async def heal(report_id: UUID,request: HealRequest,user: User=Depends(verification_user('verify:write')),db: AsyncSession=Depends(get_db)):
    report=await owned(db,user,report_id,True)
    completed(report)
    if report.version>=3: raise HTTPException(409,'Maximum two healing iterations')
    existing=(await db.execute(select(Report.id).where(Report.parent_report_id==report.id,Report.user_id==user.id))).scalars().first()
    if existing: raise HTTPException(409,'A corrected version already exists')
    available={p['id']:p for p in proposals(report) if p['applicable']}
    ids=[str(x) for x in request.correction_ids]
    if len(set(ids))!=len(ids) or any(x not in available for x in ids): raise HTTPException(422,'Invalid or duplicate correction IDs')
    try: content=apply(report.content,[available[x] for x in ids])
    except ValueError as exc: raise HTTPException(409,str(exc)) from exc
    if len(content)>500000: raise HTTPException(413,'Content too large')
    child=Report(user_id=user.id,parent_report_id=report.id,version=report.version+1,content=content,policy=report.policy)
    db.add(child)
    await db.flush()
    job=Job(report_id=child.id,status=JobStatus.QUEUED,stage=JobStage.INGESTING,checks=list(report.jobs[0].checks))
    db.add(job)
    await db.flush()
    response=VerifyResponse(job_id=job.id,report_id=child.id,status='queued')
    await db.commit()
    return response
