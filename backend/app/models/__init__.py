"""Database models package."""
# Import all models to register with SQLAlchemy
from app.models.user import User
from app.models.report import Report
from app.models.job import Job
from app.models.claim import Claim
from app.models.source import Source
from app.models.evidence import Evidence
from app.models.test_result import TestResult
from app.models.api_key import ApiKey

__all__ = [
    "User",
    "Report",
    "Job",
    "Claim",
    "Source",
    "Evidence",
    "TestResult",
    "ApiKey",
]