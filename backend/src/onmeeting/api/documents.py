"""Workspace documents: upload, status, retry, download and delete
(FR-DOC-001, FR-DOC-002)."""

import uuid
from datetime import datetime
from urllib.parse import quote

from fastapi import APIRouter, Response, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select

from onmeeting.api.deps import SessionDep, WorkspaceDep
from onmeeting.core import storage
from onmeeting.core.config import get_settings
from onmeeting.core.errors import AppError, Conflict, Forbidden, NotFound
from onmeeting.models import Document, DocumentStatus, User
from onmeeting.services.documents import CONTENT_TYPES, extension_of
from onmeeting.worker import queue_document

router = APIRouter(prefix="/api/workspaces/{workspace_id}/documents", tags=["documents"])


class DocumentOut(BaseModel):
    id: int
    filename: str
    content_type: str
    size_bytes: int
    status: str
    error: str | None
    uploaded_by: int
    uploaded_by_name: str
    created_at: datetime


def _out(document: Document, uploader: str) -> DocumentOut:
    return DocumentOut(
        id=document.id,
        filename=document.filename,
        content_type=document.content_type,
        size_bytes=document.size_bytes,
        status=document.status,
        error=document.error,
        uploaded_by=document.uploaded_by,
        uploaded_by_name=uploader,
        created_at=document.created_at,
    )


async def _get(session: SessionDep, access: WorkspaceDep, document_id: int) -> Document:
    document = await session.get(Document, document_id)
    if document is None or document.workspace_id != access.workspace.id:
        raise NotFound("Hujjat topilmadi")
    return document


@router.get("")
async def list_documents(access: WorkspaceDep, session: SessionDep) -> list[DocumentOut]:
    rows = await session.execute(
        select(Document, User.name)
        .join(User, User.id == Document.uploaded_by)
        .where(Document.workspace_id == access.workspace.id)
        .order_by(Document.created_at.desc())
    )
    return [_out(document, name) for document, name in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_documents(
    files: list[UploadFile], access: WorkspaceDep, session: SessionDep
) -> list[DocumentOut]:
    limit = get_settings().max_document_bytes
    accepted: list[tuple[UploadFile, bytes, str]] = []
    for file in files:
        name = (file.filename or "").strip()
        ext = extension_of(name)
        if ext not in CONTENT_TYPES:
            raise AppError(f"{name}: faqat PDF, DOCX, TXT va Markdown qabul qilinadi")
        data = await file.read()
        if not data:
            raise AppError(f"{name}: fayl bo'sh")
        if len(data) > limit:
            raise AppError(f"{name}: fayl {limit // (1024 * 1024)} MB dan katta")
        accepted.append((file, data, ext))

    documents = []
    for file, data, ext in accepted:
        key = f"documents/{access.workspace.id}/{uuid.uuid4().hex}{ext}"
        await storage.put_bytes(key, data, CONTENT_TYPES[ext])
        document = Document(
            workspace_id=access.workspace.id,
            uploaded_by=access.user.id,
            filename=file.filename or f"hujjat{ext}",
            content_type=CONTENT_TYPES[ext],
            size_bytes=len(data),
            storage_key=key,
            status=DocumentStatus.QUEUED,
        )
        session.add(document)
        documents.append(document)
    await session.commit()
    for document in documents:
        queue_document(document.id)
    return [_out(d, access.user.name) for d in documents]


@router.post("/{document_id}/retry")
async def retry_document(
    document_id: int, access: WorkspaceDep, session: SessionDep
) -> DocumentOut:
    document = await _get(session, access, document_id)
    if document.status != DocumentStatus.FAILED:
        raise Conflict("Faqat xato bergan hujjat qayta ishlanadi")
    document.status = DocumentStatus.QUEUED
    document.error = None
    await session.commit()
    queue_document(document.id)
    uploader = await session.get(User, document.uploaded_by)
    return _out(document, uploader.name if uploader else "")


@router.get("/{document_id}/file")
async def download_document(
    document_id: int, access: WorkspaceDep, session: SessionDep
) -> Response:
    document = await _get(session, access, document_id)
    return Response(
        await storage.get_bytes(document.storage_key),
        media_type=document.content_type,
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(document.filename)}"},
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: int, access: WorkspaceDep, session: SessionDep) -> None:
    """The uploader or the Owner deletes it; its passages leave search at once
    (the chunks are removed with it)."""
    document = await _get(session, access, document_id)
    if document.uploaded_by != access.user.id and not access.is_owner:
        raise Forbidden("Hujjatni faqat uni yuklagan odam yoki Owner o'chira oladi")
    key = document.storage_key
    await session.delete(document)
    await session.commit()
    await storage.delete(key)
