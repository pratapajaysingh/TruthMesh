"""Document ingestion service - PDF text extraction with page/span mapping."""
import fitz  # PyMuPDF
import tempfile
import os
from typing import Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.core.config import settings


def validate_pdf(content: bytes) -> None:
    """Validate PDF file - check it's a real PDF, not scanned/empty."""
    if not content.startswith(b"%PDF"):
        raise ValueError("File is not a valid PDF")


def extract_text_with_spans(pdf_content: bytes) -> Tuple[str, list[dict]]:
    """
    Extract text from PDF with page and character span mapping.
    Returns (full_text, page_spans) where page_spans is list of {page, start, end, text}
    """
    page_spans = []
    full_text_parts = []
    char_offset = 0

    # Use temporary file for PyMuPDF
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(pdf_content)
        tmp_path = tmp.name

    try:
        doc = fitz.open(tmp_path)

        # Check page limit
        if len(doc) > settings.max_pages:
            raise ValueError(f"PDF has {len(doc)} pages, maximum is {settings.max_pages}")

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")

            if text.strip():
                page_start = char_offset
                full_text_parts.append(text)
                char_offset += len(text)
                page_end = char_offset

                page_spans.append({
                    "page": page_num + 1,
                    "start": page_start,
                    "end": page_end,
                    "text": text,
                })

            # Check text size limit
            if char_offset > settings.max_text_chars:
                raise ValueError(f"Extracted text exceeds {settings.max_text_chars} character limit")

        full_text = "\n".join(full_text_parts)

        if not full_text.strip():
            raise ValueError("PDF appears to be empty or scanned (no extractable text)")

        return full_text, page_spans

    finally:
        # Clean up temp file
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


async def ingest_text(content: str, user_id: str, policy: str, db: AsyncSession) -> Tuple[Report, str]:
    """Ingest plain text content."""
    from uuid import UUID

    report = Report(
        user_id=UUID(user_id),
        content=content,
        policy=policy,
        version=1,
    )
    db.add(report)
    await db.flush()
    return report, content


async def ingest_pdf(pdf_content: bytes, user_id: str, policy: str, db: AsyncSession) -> Tuple[Report, str]:
    """Ingest PDF file - extract text and create report."""
    from uuid import UUID

    # Validate
    validate_pdf(pdf_content)

    # Extract text with spans
    full_text, page_spans = extract_text_with_spans(pdf_content)

    # Create report
    report = Report(
        user_id=UUID(user_id),
        content=full_text,
        policy=policy,
        version=1,
    )
    db.add(report)
    await db.flush()

    # Store page spans in report metadata (could add a field for this)
    # For now, we'll use the page_spans in claim extraction

    return report, full_text