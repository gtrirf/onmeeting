"""Bot meetings and their outputs: transcript, summary, spoken summary and the
JSON transcript file (ADR-0008)."""

import json
from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import select

from onmeeting.api.deps import SessionDep, WorkspaceDep
from onmeeting.core import storage
from onmeeting.core.errors import Conflict, Forbidden, NotFound
from onmeeting.integrations.attendee import attendee_client
from onmeeting.models import Meeting, MeetingStatus, MeetingSummary, TranscriptSegment, User
from onmeeting.services.meetings import start_bot_meeting
from onmeeting.worker import queue_processing

router = APIRouter(prefix="/api/workspaces/{workspace_id}/meetings", tags=["meetings"])

StatusName = Literal[
    "joining", "waiting_room", "recording", "bot_finishing", "processing", "completed", "failed"
]


class MeetingIn(BaseModel):
    meeting_url: HttpUrl
    title: str | None = Field(default=None, max_length=300)
    stt_language: Literal["auto", "uz", "ru", "en"] = "auto"


class MeetingOut(BaseModel):
    id: int
    title: str
    meeting_url: str | None
    platform: str
    stt_language: str
    status: StatusName
    created_by: int
    created_by_name: str
    started_at: datetime | None
    ended_at: datetime | None
    failure_reason: str | None
    has_recording: bool
    created_at: datetime


class SegmentOut(BaseModel):
    speaker: str | None
    start_ms: int
    end_ms: int
    text: str


class SummaryOut(BaseModel):
    language: str
    summary: str
    decisions: list[dict[str, Any]]
    action_items: list[dict[str, Any]]
    has_audio: bool


class MeetingDetailOut(MeetingOut):
    summary: SummaryOut | None


def _out(meeting: Meeting, creator_name: str) -> MeetingOut:
    return MeetingOut(
        id=meeting.id,
        title=meeting.title,
        meeting_url=meeting.meeting_url,
        platform=meeting.platform,
        stt_language=meeting.stt_language,
        status=MeetingStatus(meeting.status).name.lower(),  # type: ignore[arg-type]
        created_by=meeting.created_by,
        created_by_name=creator_name,
        started_at=meeting.started_at,
        ended_at=meeting.ended_at,
        failure_reason=meeting.failure_reason,
        has_recording=meeting.recording_key is not None,
        created_at=meeting.created_at,
    )


async def _get(session: SessionDep, access: WorkspaceDep, meeting_id: int) -> Meeting:
    meeting = await session.get(Meeting, meeting_id)
    if meeting is None or meeting.workspace_id != access.workspace.id:
        raise NotFound("Meeting topilmadi")
    return meeting


@router.get("")
async def list_meetings(access: WorkspaceDep, session: SessionDep) -> list[MeetingOut]:
    rows = await session.execute(
        select(Meeting, User.name)
        .join(User, User.id == Meeting.created_by)
        .where(Meeting.workspace_id == access.workspace.id)
        .order_by(Meeting.created_at.desc())
    )
    return [_out(meeting, name) for meeting, name in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_meeting(body: MeetingIn, access: WorkspaceDep, session: SessionDep) -> MeetingOut:
    """Send the bot into a Zoom, Google Meet or Teams meeting."""
    url = str(body.meeting_url)
    title = (body.title or "").strip() or f"Meeting {datetime.now():%d.%m.%Y %H:%M}"
    async with attendee_client() as attendee:
        meeting = await start_bot_meeting(
            session,
            attendee,
            workspace_id=access.workspace.id,
            user_id=access.user.id,
            meeting_url=url,
            title=title,
            stt_language=body.stt_language,
        )
    return _out(meeting, access.user.name)


@router.get("/{meeting_id}")
async def get_meeting(
    meeting_id: int, access: WorkspaceDep, session: SessionDep
) -> MeetingDetailOut:
    meeting = await _get(session, access, meeting_id)
    creator = await session.get(User, meeting.created_by)
    summary = await session.scalar(
        select(MeetingSummary).where(MeetingSummary.meeting_id == meeting.id)
    )
    return MeetingDetailOut(
        **_out(meeting, creator.name if creator else "").model_dump(),
        summary=SummaryOut(
            language=summary.language,
            summary=summary.summary,
            decisions=summary.decisions,
            action_items=summary.action_items,
            has_audio=summary.audio_key is not None,
        )
        if summary
        else None,
    )


@router.get("/{meeting_id}/transcript")
async def get_transcript(
    meeting_id: int, access: WorkspaceDep, session: SessionDep
) -> list[SegmentOut]:
    meeting = await _get(session, access, meeting_id)
    segments = await session.scalars(
        select(TranscriptSegment)
        .where(TranscriptSegment.meeting_id == meeting.id)
        .order_by(TranscriptSegment.position)
    )
    return [
        SegmentOut(speaker=s.speaker, start_ms=s.start_ms, end_ms=s.end_ms, text=s.text)
        for s in segments
    ]


@router.get("/{meeting_id}/transcript.json")
async def download_transcript(
    meeting_id: int, access: WorkspaceDep, session: SessionDep
) -> Response:
    """The JSON transcript output file (ADR-0008)."""
    meeting = await _get(session, access, meeting_id)
    segments = await get_transcript(meeting_id, access, session)
    document = {
        "meeting": {
            "id": meeting.id,
            "title": meeting.title,
            "platform": meeting.platform,
            "language": meeting.stt_language,
            "started_at": meeting.started_at.isoformat() if meeting.started_at else None,
            "ended_at": meeting.ended_at.isoformat() if meeting.ended_at else None,
        },
        "segments": [s.model_dump() for s in segments],
    }
    return Response(
        json.dumps(document, ensure_ascii=False, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="meeting-{meeting.id}-transcript.json"'
        },
    )


@router.get("/{meeting_id}/audio/{kind}")
async def get_audio(
    meeting_id: int,
    kind: Literal["summary", "recording"],
    access: WorkspaceDep,
    session: SessionDep,
) -> Response:
    meeting = await _get(session, access, meeting_id)
    if kind == "recording":
        key = meeting.recording_key
    else:
        summary = await session.scalar(
            select(MeetingSummary).where(MeetingSummary.meeting_id == meeting.id)
        )
        key = summary.audio_key if summary else None
    if key is None:
        raise NotFound("Audio hali tayyor emas")
    return Response(await storage.get_bytes(key), media_type="audio/mpeg")


@router.post("/{meeting_id}/leave")
async def leave_meeting(meeting_id: int, access: WorkspaceDep, session: SessionDep) -> MeetingOut:
    """Ask the bot to leave now; processing starts once it has left."""
    meeting = await _get(session, access, meeting_id)
    if meeting.bot_id is None or meeting.status not in MeetingStatus.bot_active():
        raise Conflict("Bot meeting'da emas")
    async with attendee_client() as attendee:
        await attendee.leave(meeting.bot_id)
    return _out(meeting, access.user.name)


@router.post("/{meeting_id}/retry")
async def retry_meeting(meeting_id: int, access: WorkspaceDep, session: SessionDep) -> MeetingOut:
    """Run processing again for a failed meeting whose bot has finished."""
    meeting = await _get(session, access, meeting_id)
    if meeting.status != MeetingStatus.FAILED or meeting.ended_at is None:
        raise Conflict("Faqat bot tugagandan keyin xato bergan meeting qayta ishlanadi")
    meeting.status = MeetingStatus.PROCESSING
    meeting.failure_reason = None
    await session.commit()
    queue_processing(meeting.id)
    return _out(meeting, access.user.name)


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(meeting_id: int, access: WorkspaceDep, session: SessionDep) -> None:
    """The creator or the Owner deletes a finished meeting with all its outputs."""
    meeting = await _get(session, access, meeting_id)
    if meeting.created_by != access.user.id and not access.is_owner:
        raise Forbidden("Meeting'ni faqat uni yaratgan odam yoki Owner o'chira oladi")
    if meeting.status in MeetingStatus.bot_active() or meeting.status == MeetingStatus.PROCESSING:
        raise Conflict("Bot ishlayotgan yoki qayta ishlanayotgan meeting'ni o'chirib bo'lmaydi")
    summary = await session.scalar(
        select(MeetingSummary).where(MeetingSummary.meeting_id == meeting.id)
    )
    keys = [k for k in (meeting.recording_key, summary.audio_key if summary else None) if k]
    await session.delete(meeting)
    await session.commit()
    for key in keys:
        await storage.delete(key)
