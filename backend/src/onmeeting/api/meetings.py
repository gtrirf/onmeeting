"""Meetings (bot or microphone) and their outputs: transcript, summary, spoken
summary and the JSON transcript file (ADR-0008)."""

import json
import logging
import tempfile
from datetime import datetime
from pathlib import Path, PurePath
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Form, Response, UploadFile, status
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import select

from onmeeting.api.deps import SessionDep, WorkspaceDep
from onmeeting.core import progress, storage
from onmeeting.core.clock import default_title
from onmeeting.core.db import utcnow
from onmeeting.core.errors import AppError, Conflict, Forbidden, NotFound, UpstreamError
from onmeeting.core.security import create_media_token
from onmeeting.integrations.attendee import attendee_client
from onmeeting.models import (
    Meeting,
    MeetingParticipant,
    MeetingStatus,
    MeetingSummary,
    TranscriptSegment,
    User,
)
from onmeeting.services import audio
from onmeeting.services.meetings import (
    LEAVABLE_STATES,
    apply_bot_state,
    live_participants,
    start_bot_meeting,
)
from onmeeting.worker import queue_processing

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/workspaces/{workspace_id}/meetings", tags=["meetings"])

MAX_RECORDING_BYTES = 2 * 1024 * 1024 * 1024
AUDIO_TYPES = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
    ".mp4": "audio/mp4",
    ".flac": "audio/flac",
}
VIDEO_TYPES = {
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
    ".mkv": "video/x-matroska",
    ".m4v": "video/mp4",
}


def is_video_key(key: str | None) -> bool:
    """An uploaded video file (offline meetings)."""
    return key is not None and PurePath(key).stem == "video"


def media_type_of(key: str) -> str:
    ext = PurePath(key).suffix.lower()
    if is_video_key(key):
        return VIDEO_TYPES.get(ext, "video/mp4")
    return AUDIO_TYPES.get(ext, "audio/mpeg")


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
    has_video: bool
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


class ParticipantOut(BaseModel):
    name: str
    is_host: bool
    joined_at: datetime | None
    left_at: datetime | None
    speaking_ms: int


class MeetingDetailOut(MeetingOut):
    summary: SummaryOut | None
    participants: list[ParticipantOut]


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
        has_video=is_video_key(meeting.recording_key),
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
    title = (body.title or "").strip() or default_title("Meeting")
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


@router.post("/recordings", status_code=status.HTTP_201_CREATED)
async def upload_recording(
    access: WorkspaceDep,
    session: SessionDep,
    file: UploadFile,
    title: Annotated[str, Form(max_length=300)] = "",
    stt_language: Annotated[Literal["auto", "uz", "ru", "en"], Form()] = "auto",
    started_at: Annotated[datetime | None, Form()] = None,
) -> MeetingOut:
    """An offline meeting: a microphone recording, or an audio or video file.
    The upload is written to disk in parts, so large videos are not held in memory."""
    ext = PurePath(file.filename or "").suffix.lower() or ".webm"
    if ext not in AUDIO_TYPES and ext not in VIDEO_TYPES:
        raise AppError("Fayl formati qo'llab-quvvatlanmaydi")

    with tempfile.TemporaryDirectory(prefix="upload-") as tmp:
        local = Path(tmp) / f"upload{ext}"
        size = 0
        with local.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_RECORDING_BYTES:
                    raise AppError(f"Fayl {MAX_RECORDING_BYTES // 1024**3} GB dan katta")
                out.write(chunk)
        if size == 0:
            raise AppError("Yozuv bo'sh")
        video = await audio.has_video(local)

        now = utcnow()
        meeting = Meeting(
            workspace_id=access.workspace.id,
            created_by=access.user.id,
            title=title.strip() or default_title("Offline meeting"),
            stt_language=stt_language,
            platform="offline",
            status=MeetingStatus.PROCESSING,
            started_at=started_at or now,
            ended_at=now,
        )
        session.add(meeting)
        await session.flush()
        key = f"meetings/{meeting.id}/{'video' if video else 'recording'}{ext}"
        await storage.put_file(key, local, media_type_of(key))
    meeting.recording_key = key
    await session.commit()
    queue_processing(meeting.id)
    return _out(meeting, access.user.name)


class LiveParticipant(BaseModel):
    name: str
    speaking: bool


class LiveOut(BaseModel):
    status: StatusName
    step: str | None
    participants: list[LiveParticipant]


@router.get("/{meeting_id}/live")
async def live(meeting_id: int, access: WorkspaceDep, session: SessionDep) -> LiveOut:
    """What is happening now: who is in the meeting and speaking (bot meetings),
    and the current processing step."""
    meeting = await _get(session, access, meeting_id)
    participants: list[LiveParticipant] = []
    if meeting.bot_id and meeting.status in MeetingStatus.bot_active():
        async with attendee_client() as attendee:
            try:
                # While someone watches, follow the bot every few seconds rather
                # than waiting for the scheduler.
                bot = await attendee.get_bot(meeting.bot_id)
                await apply_bot_state(session, meeting, bot, queue_processing)
                await session.refresh(meeting)
                events = (
                    await attendee.list_participant_events(meeting.bot_id)
                    if meeting.status in (MeetingStatus.RECORDING, MeetingStatus.WAITING_ROOM)
                    else []
                )
            except UpstreamError:
                events = []
        participants = [LiveParticipant(**p) for p in live_participants(events)]
    return LiveOut(
        status=MeetingStatus(meeting.status).name.lower(),  # type: ignore[arg-type]
        step=await progress.get_step(meeting.id),
        participants=participants,
    )


@router.get("/{meeting_id}")
async def get_meeting(
    meeting_id: int, access: WorkspaceDep, session: SessionDep
) -> MeetingDetailOut:
    meeting = await _get(session, access, meeting_id)
    creator = await session.get(User, meeting.created_by)
    summary = await session.scalar(
        select(MeetingSummary).where(MeetingSummary.meeting_id == meeting.id)
    )
    participants = await session.scalars(
        select(MeetingParticipant)
        .where(MeetingParticipant.meeting_id == meeting.id)
        .order_by(MeetingParticipant.joined_at.nulls_last(), MeetingParticipant.name)
    )
    return MeetingDetailOut(
        **_out(meeting, creator.name if creator else "").model_dump(),
        participants=[
            ParticipantOut(
                name=p.name,
                is_host=p.is_host,
                joined_at=p.joined_at,
                left_at=p.left_at,
                speaking_ms=p.speaking_ms,
            )
            for p in participants
        ],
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


class MediaOut(BaseModel):
    url: str
    content_type: str
    is_video: bool


@router.get("/{meeting_id}/media/{kind}")
async def media_link(
    meeting_id: int,
    kind: Literal["summary", "recording"],
    access: WorkspaceDep,
    session: SessionDep,
) -> MediaOut:
    """A short-lived link to the original recording (audio or video) or the
    spoken summary, streamed with byte ranges so players can seek."""
    meeting = await _get(session, access, meeting_id)
    if kind == "recording":
        key = meeting.recording_key
    else:
        summary = await session.scalar(
            select(MeetingSummary).where(MeetingSummary.meeting_id == meeting.id)
        )
        key = summary.audio_key if summary else None
    if key is None:
        raise NotFound("Media hali tayyor emas")
    content_type = media_type_of(key)
    return MediaOut(
        url=f"/api/media/{create_media_token(key, content_type)}",
        content_type=content_type,
        is_video=is_video_key(key),
    )


@router.post("/{meeting_id}/leave")
async def leave_meeting(meeting_id: int, access: WorkspaceDep, session: SessionDep) -> MeetingOut:
    """Ask the bot to leave now; processing starts once it has left.

    Our status can lag behind the bot (the meeting may have just ended), so the
    bot's real state is read first; a bot that already left is not an error."""
    meeting = await _get(session, access, meeting_id)
    if meeting.bot_id is None or meeting.status not in MeetingStatus.bot_active():
        raise Conflict("Bot meeting'da emas")
    async with attendee_client() as attendee:
        bot = await attendee.get_bot(meeting.bot_id)
        if bot.state in LEAVABLE_STATES:
            bot = await attendee.leave(meeting.bot_id)
    await apply_bot_state(session, meeting, bot, queue_processing)
    await session.refresh(meeting)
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
    bot_id = meeting.bot_id
    await session.delete(meeting)
    await session.commit()
    if bot_id:
        # The bot's recording (and video) on Attendee goes too.
        async with attendee_client() as attendee:
            try:
                await attendee.delete_data(bot_id)
            except UpstreamError:
                log.warning("could not delete Attendee data of bot %s", bot_id, exc_info=True)
    # Recording, spoken summary and per-participant audio all live under this prefix.
    for key in await storage.list_keys(f"meetings/{meeting_id}/"):
        await storage.delete(key)
