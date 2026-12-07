"""Services package."""
from app.services.ingestion import ingest_text, ingest_pdf

__all__ = ["ingest_text", "ingest_pdf"]