
import asyncio
import logging
from datetime import datetime

from sqlalchemy import select

from app.core.database import async_session_maker
from app.core.config import settings

from app.models.job import Job, JobStatus, JobStage
from app.models.report import Report, ReleaseStatus
from app.models.claim import Claim, ClaimStatus, ClaimCategory
from app.models.test_result import TestResult, TestType, TestStatus
from app.models.source import Source
from app.models.evidence import Evidence, EvidenceRelationship

from app.workflows.verification import extract, validate, reconcile_results


logger = logging.getLogger(__name__)


# ==========================================
# CLAIM VERDICT AGGREGATION
# ==========================================

def aggregate_claim_status(results):

    if "fail" in results:
        return ClaimStatus.FAIL

    if "error" in results:
        return ClaimStatus.REVIEW

    if "insufficient_evidence" in results:
        return ClaimStatus.REVIEW

    applicable = [
        result
        for result in results
        if result != "not_applicable"
    ]

    if applicable and all(
        result == "pass"
        for result in applicable
    ):
        return ClaimStatus.PASS

    return ClaimStatus.REVIEW


# ==========================================
# SAVE EVIDENCE
# ==========================================

async def save_evidence(db, claim, sources):

    evidence_ids = []

    for src in sources:

        doi = src.get("doi")
        url = src.get("url")

        if not doi and not url:
            continue

        if doi:
            query = select(Source).where(
                Source.doi == doi
            )
        else:
            query = select(Source).where(
                Source.canonical_url == url
            )

        source = (
            await db.execute(query)
        ).scalars().first()

        if source is None and url:
            source = (
                await db.execute(
                    select(Source).where(
                        Source.canonical_url == url
                    )
                )
            ).scalars().first()

        if source is None:

            source = Source(
                doi=doi,
                canonical_url=url,
                title=src.get("title") or "Untitled"
            )

            db.add(source)
            await db.flush()

        relationship = src.get(
            "relationship",
            "insufficient"
        )

        try:
            relationship = EvidenceRelationship(
                relationship
            )
        except ValueError:
            relationship = EvidenceRelationship.INSUFFICIENT

        evidence = Evidence(
            claim_id=claim.id,
            source_id=source.id,
            excerpt=src.get("excerpt") or "",
            rel_type=relationship,
            limitations=src.get(
                "limitations",
                "Human verification recommended."
            )
        )

        db.add(evidence)
        await db.flush()

        evidence_ids.append(str(evidence.id))

    return evidence_ids


# ==========================================
# PROCESS AUDIT
# ==========================================

async def process(job_id):

    async with async_session_maker() as db:

        job = await db.get(Job, job_id)

        if job is None:
            raise RuntimeError("Audit job not found.")

        report = await db.get(Report, job.report_id)

        if report is None:
            raise RuntimeError("Audit report not found.")

        content = report.content

        claims = await extract(content)

        if not claims:
            raise RuntimeError(
                "No verifiable claims extracted."
            )

        job.stage = JobStage.RUNNING_VALIDATORS
        await db.commit()

        statuses = []

        for item in claims:

            claim = Claim(
                report_id=report.id,
                claim_text=item["text"],
                category=ClaimCategory(item["category"]),
                span_start=item["start"],
                span_end=item["start"] + len(item["text"])
            )

            db.add(claim)
            await db.flush()

            results = []
            collected = []

            for kind in job.checks:

                try:

                    state, reason, details, sources = (
                        await validate(item, kind)
                    )

                    state = TestStatus(state).value

                except Exception:

                    logger.exception(
                        "Validator %s failed for claim %s",
                        kind,
                        claim.id
                    )

                    state = "error"
                    reason = (
                        "Validator execution failed. "
                        "Check backend logs."
                    )
                    details = {}
                    sources = []

                collected.append((kind, state, reason, details, sources))

            for kind, state, reason, details, sources in reconcile_results(item, collected):
                evidence_ids = await save_evidence(
                    db,
                    claim,
                    sources
                )

                test_result = TestResult(
                    claim_id=claim.id,
                    test_type=TestType(kind),
                    status=TestStatus(state),
                    rationale=reason,
                    details=details,
                    evidence_ids=evidence_ids
                )

                db.add(test_result)
                results.append(state)

            claim.status = aggregate_claim_status(results)

            statuses.append(claim.status)

        # Conservative release policy.
        # A passed individual check does not certify
        # the entire research document.

        if ClaimStatus.FAIL in statuses:
            report.release_status = ReleaseStatus.BLOCKED
        else:
            report.release_status = ReleaseStatus.REVIEW

        job.status = JobStatus.COMPLETED
        job.stage = JobStage.COMPLETED
        job.completed_at = datetime.utcnow()

        await db.commit()

        logger.info(
            "Audit completed: %s, claims=%s",
            job_id,
            len(claims)
        )


# ==========================================
# BACKGROUND WORKER
# ==========================================

async def run_worker():

    while True:

        try:

            async with async_session_maker() as db:

                job = (
                    await db.execute(
                        select(Job)
                        .where(
                            Job.status == JobStatus.QUEUED
                        )
                        .order_by(Job.created_at)
                        .limit(1)
                        .with_for_update(skip_locked=True)
                    )
                ).scalars().first()

                if job:

                    jid = job.id

                    job.status = JobStatus.RUNNING
                    job.stage = JobStage.EXTRACTING_CLAIMS
                    job.started_at = datetime.utcnow()

                    await db.commit()

                else:
                    jid = None

            if jid:

                try:

                    await asyncio.wait_for(
                        process(jid),
                        settings.job_timeout_seconds
                    )

                except Exception:

                    logger.exception(
                        "Verification failed for job %s",
                        jid
                    )

                    async with async_session_maker() as db:

                        job = await db.get(Job, jid)

                        if job is not None:

                            job.status = JobStatus.FAILED
                            job.stage = JobStage.FAILED

                            job.error = (
                                "Verification failed or timed out. "
                                "Check backend logs."
                            )

                            job.completed_at = datetime.utcnow()

                            await db.commit()

        except Exception:

            logger.exception("Worker polling failed")

        await asyncio.sleep(
            settings.worker_poll_interval
        )
