"""Search index shared by documents and meeting transcripts.

Passages are embedded once and stored in `chunks`. A question is answered from
the nearest passages of the asker's workspace only, reranked, and cut off below
a minimum score (the AI server guide, "Answer from your documents").
"""

from dataclasses import dataclass
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from onmeeting.core.config import get_settings
from onmeeting.integrations.zehn import ZehnClient
from onmeeting.models import Chunk, Document, Meeting, TranscriptSegment

PASSAGE_CHARS = 1200
OVERLAP_CHARS = 150


@dataclass(frozen=True)
class Passage:
    text: str
    locator: dict[str, Any]


@dataclass(frozen=True)
class Evidence:
    chunk: Chunk
    title: str
    score: float


def split_text(text: str, limit: int = PASSAGE_CHARS, overlap: int = OVERLAP_CHARS) -> list[str]:
    """Split at paragraph or sentence boundaries into passages of about `limit`
    characters, repeating a short overlap so a fact cut in two is still found."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return [text] if text else []
    passages: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + limit, len(text))
        if end < len(text):
            boundary = max(
                text.rfind(". ", start, end),
                text.rfind("? ", start, end),
                text.rfind("! ", start, end),
            )
            if boundary > start + limit // 2:
                end = boundary + 1
        passages.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return passages


def transcript_passages(segments: list[TranscriptSegment]) -> list[Passage]:
    """Group consecutive transcript segments into passages that keep the speaker
    and start time of their first line, so an answer can cite them."""
    passages: list[Passage] = []
    lines: list[str] = []
    first: TranscriptSegment | None = None
    for segment in segments:
        line = f"{segment.speaker or 'Speaker'}: {segment.text}"
        if lines and sum(len(x) for x in lines) + len(line) > PASSAGE_CHARS:
            passages.append(_transcript_passage(first, lines))
            lines, first = [], None
        first = first or segment
        lines.append(line)
    if lines:
        passages.append(_transcript_passage(first, lines))
    return passages


def _transcript_passage(first: TranscriptSegment | None, lines: list[str]) -> Passage:
    assert first is not None
    return Passage("\n".join(lines), {"start_ms": first.start_ms, "speaker": first.speaker})


async def replace_chunks(
    session: AsyncSession,
    ai: ZehnClient,
    *,
    workspace_id: int,
    passages: list[Passage],
    document_id: int | None = None,
    meeting_id: int | None = None,
) -> int:
    """Embed the passages and store them in place of the source's old chunks."""
    source = Chunk.document_id == document_id if document_id else Chunk.meeting_id == meeting_id
    await session.execute(delete(Chunk).where(source))
    if not passages:
        return 0
    vectors = await ai.embed([p.text for p in passages])
    model = get_settings().zehn_embed_model
    session.add_all(
        Chunk(
            workspace_id=workspace_id,
            document_id=document_id,
            meeting_id=meeting_id,
            position=index,
            text=passage.text,
            locator=passage.locator,
            embedding=vector,
            embedding_model=model,
        )
        for index, (passage, vector) in enumerate(zip(passages, vectors, strict=True))
    )
    return len(passages)


async def retrieve(
    session: AsyncSession, ai: ZehnClient, *, workspace_id: int, query: str
) -> list[Evidence]:
    settings = get_settings()
    [query_vector] = await ai.embed([query])
    rows = (
        await session.execute(
            select(Chunk, Document.filename, Meeting.title)
            .outerjoin(Document, Document.id == Chunk.document_id)
            .outerjoin(Meeting, Meeting.id == Chunk.meeting_id)
            .where(
                Chunk.workspace_id == workspace_id,
                Chunk.embedding_model == settings.zehn_embed_model,
            )
            .order_by(Chunk.embedding.cosine_distance(query_vector))
            .limit(settings.retrieval_candidates)
        )
    ).all()
    if not rows:
        return []
    ranked = await ai.rerank(
        query, [chunk.text for chunk, _, _ in rows], top_n=settings.retrieval_top_n
    )
    evidence = []
    for result in ranked:
        if result.relevance_score < settings.rerank_min_score:
            continue
        chunk, filename, meeting_title = rows[result.index]
        evidence.append(Evidence(chunk, filename or meeting_title or "", result.relevance_score))
    return evidence
