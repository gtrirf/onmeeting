"""Document text extraction and indexing (FR-DOC-001, FR-DOC-002)."""

import io
import logging
from pathlib import PurePath

from docx import Document as DocxFile
from pypdf import PdfReader
from sqlalchemy.ext.asyncio import AsyncSession

from onmeeting.core import storage
from onmeeting.integrations.zehn import ZehnClient
from onmeeting.models import Document, DocumentStatus
from onmeeting.services.knowledge import Passage, replace_chunks, split_text

log = logging.getLogger(__name__)

CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
}


class ExtractionError(ValueError):
    pass


def extension_of(filename: str) -> str:
    return PurePath(filename).suffix.lower()


def extract_pages(filename: str, data: bytes) -> list[tuple[int | None, str]]:
    """Text of the file as (page number or None, text) pairs."""
    ext = extension_of(filename)
    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        return [(n, page.extract_text() or "") for n, page in enumerate(reader.pages, start=1)]
    if ext == ".docx":
        document = DocxFile(io.BytesIO(data))
        return [(None, "\n".join(p.text for p in document.paragraphs))]
    if ext in (".txt", ".md"):
        return [(None, data.decode("utf-8", errors="replace"))]
    raise ExtractionError(f"Qo'llab-quvvatlanmaydigan format: {ext}")


def to_passages(pages: list[tuple[int | None, str]]) -> list[Passage]:
    return [
        Passage(text, {"page": page} if page else {})
        for page, page_text in pages
        for text in split_text(page_text)
    ]


async def index_document(session: AsyncSession, ai: ZehnClient, document: Document) -> None:
    """Extract, embed and store the document, recording the outcome on it."""
    document.status = DocumentStatus.PROCESSING
    document.error = None
    await session.commit()
    try:
        data = await storage.get_bytes(document.storage_key)
        passages = to_passages(extract_pages(document.filename, data))
        if not passages:
            raise ExtractionError("Matn topilmadi (fayl skan qilingan rasm bo'lishi mumkin)")
        await replace_chunks(
            session,
            ai,
            workspace_id=document.workspace_id,
            document_id=document.id,
            passages=passages,
        )
        document.status = DocumentStatus.READY
    except Exception as exc:
        log.exception("document %s failed", document.id)
        await session.rollback()
        document.status = DocumentStatus.FAILED
        document.error = str(exc)[:1000]
    await session.commit()
