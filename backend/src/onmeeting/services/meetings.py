"""Meeting bot lifecycle: send a bot, and follow its state from webhooks or polling."""

import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from onmeeting.core.config import get_settings
from onmeeting.core.db import utcnow
from onmeeting.core.errors import AppError
from onmeeting.integrations.attendee import (
    AttendeeClient,
    AttendeeError,
    Bot,
    ParticipantEvent,
    detect_platform,
)
from onmeeting.models import Meeting, MeetingStatus
from onmeeting.services.participant_audio import stream_token

log = logging.getLogger(__name__)

# Attendee bot state -> meeting status. "ended" is handled separately, because
# it hands the meeting over to processing.
_STATE_MAP = {
    "ready": MeetingStatus.JOINING,
    "scheduled": MeetingStatus.JOINING,
    "staged": MeetingStatus.JOINING,
    "joining": MeetingStatus.JOINING,
    "waiting_room": MeetingStatus.WAITING_ROOM,
    "joined_not_recording": MeetingStatus.RECORDING,
    "joined_recording": MeetingStatus.RECORDING,
    "joined_recording_paused": MeetingStatus.RECORDING,
    "joined_recording_permission_denied": MeetingStatus.RECORDING,
    "joining_breakout_room": MeetingStatus.RECORDING,
    "leaving_breakout_room": MeetingStatus.RECORDING,
    "leaving": MeetingStatus.BOT_FINISHING,
    "post_processing": MeetingStatus.BOT_FINISHING,
}
# Bot states in which Attendee accepts a leave request.
LEAVABLE_STATES = {
    "staged",
    "joining",
    "waiting_room",
    "joined_not_recording",
    "joined_recording",
    "joined_recording_paused",
    "joined_recording_permission_denied",
    "joining_breakout_room",
    "leaving_breakout_room",
}
_FAILED_STATES = {"fatal_error", "data_deleted"}

# Human-readable reasons for Attendee event codes (type or sub_type) that end a
# meeting badly. Sub-types are checked first, as they are more specific.
_EVENT_REASONS = {
    "meeting_not_found": "Meeting topilmadi: havolani tekshiring",
    "unpublished_zoom_app": (
        "Zoom ilovasi hali tasdiqlanmagan: bot faqat ilova egasining Zoom akkauntidagi "
        "meeting'larga kira oladi"
    ),
    "zoom_authorization_failed": "Zoom ilova kalitlari noto'g'ri (Attendee sozlamalari)",
    "request_to_join_denied": "Botni meeting'ga kiritishmadi",
    "waiting_room_timeout_exceeded": "Bot kutish zalida juda uzoq qoldi",
    "meeting_not_started_waiting_for_host": "Meeting boshlanmagan, host kutilmoqda edi",
    "meeting_ended_before_bot_joined": "Bot kirishidan oldin meeting tugadi",
    "login_required": "Meeting'ga kirish uchun akkaunt talab qilinadi",
    "blocked_by_captcha": "Bot captcha bilan to'sildi",
    "unable_to_connect_to_meeting": "Bot meeting'ga ulana olmadi",
    "could_not_join_meeting": "Bot meeting'ga kira olmadi",
    "fatal_error": "Bot xato bilan to'xtadi",
}


async def start_bot_meeting(
    session: AsyncSession,
    attendee: AttendeeClient,
    *,
    workspace_id: int,
    user_id: int,
    meeting_url: str,
    title: str,
    stt_language: str,
) -> Meeting:
    meeting = Meeting(
        workspace_id=workspace_id,
        created_by=user_id,
        title=title,
        meeting_url=meeting_url,
        stt_language=stt_language,
        platform=detect_platform(meeting_url),
        status=MeetingStatus.JOINING,
    )
    session.add(meeting)
    await session.flush()

    settings = get_settings()
    webhook_url = audio_url = None
    public = (settings.public_base_url or "").rstrip("/")
    if public.startswith("https://"):
        # Attendee can reach us: stream each participant's audio separately, and
        # push state changes when a webhook secret is configured.
        host = public.removeprefix("https://")
        audio_url = f"wss://{host}/ws/attendee/audio/{meeting.id}?token={stream_token(meeting.id)}"
        if settings.attendee_webhook_secret and settings.attendee_webhook_secret.get_secret_value():
            webhook_url = f"{public}/api/webhooks/attendee"
    try:
        bot = await attendee.create_bot(
            meeting_url,
            bot_name=settings.bot_name,
            deduplication_key=f"onmeeting-meeting-{meeting.id}",
            metadata={"meeting_id": str(meeting.id), "workspace_id": str(workspace_id)},
            webhook_url=webhook_url,
            per_participant_audio_url=audio_url,
        )
    except AttendeeError as exc:
        await session.rollback()
        if "Zoom App credentials" in exc.message:
            raise AppError(
                "Zoom'ga ulanish uchun Attendee'ga Zoom ilova kalitlari (Client ID va Client "
                "Secret) qo'shilmagan. Attendee -> Settings -> Credentials bo'limida qo'shing."
            ) from exc
        raise
    except Exception:
        await session.rollback()
        raise
    meeting.bot_id = bot.id
    await session.commit()
    return meeting


async def apply_bot_state(
    session: AsyncSession,
    meeting: Meeting,
    bot: Bot,
    on_ended: Callable[[int], None],
) -> None:
    """Move the meeting to the status matching the bot's state.

    When the bot has ended, the meeting moves to PROCESSING exactly once (a
    conditional UPDATE guards against a webhook and the poller racing) and
    `on_ended` queues the processing job.
    """
    if bot.state == "ended":
        claimed = await session.execute(
            update(Meeting)
            .where(Meeting.id == meeting.id, Meeting.status.in_(MeetingStatus.bot_active()))
            .values(status=MeetingStatus.PROCESSING, ended_at=meeting.ended_at or utcnow())
        )
        await session.commit()
        if claimed.rowcount:
            on_ended(meeting.id)
        return

    if bot.state in _FAILED_STATES:
        if meeting.status in MeetingStatus.bot_active():
            meeting.status = MeetingStatus.FAILED
            meeting.failure_reason = _failure_reason(bot)
            meeting.ended_at = meeting.ended_at or utcnow()
            await session.commit()
        return

    status = _STATE_MAP.get(bot.state)
    if status is None or meeting.status not in MeetingStatus.bot_active():
        return
    if status == MeetingStatus.RECORDING and meeting.started_at is None:
        meeting.started_at = _first_event_time(bot, "joined_meeting") or utcnow()
    if status == MeetingStatus.BOT_FINISHING and meeting.ended_at is None:
        meeting.ended_at = utcnow()
    meeting.status = status
    await session.commit()


async def poll_active_bots(
    session: AsyncSession, attendee: AttendeeClient, on_ended: Callable[[int], None]
) -> None:
    """Fallback when Attendee cannot reach us with webhooks."""
    meetings = (
        await session.scalars(
            select(Meeting).where(
                Meeting.bot_id.is_not(None), Meeting.status.in_(MeetingStatus.bot_active())
            )
        )
    ).all()
    for meeting in meetings:
        assert meeting.bot_id is not None
        try:
            bot = await attendee.get_bot(meeting.bot_id)
        except Exception:
            log.exception("polling bot %s failed", meeting.bot_id)
            continue
        await apply_bot_state(session, meeting, bot, on_ended)


async def requeue_stuck_processing(session: AsyncSession, on_ended: Callable[[int], None]) -> None:
    """Queue processing again for meetings that stopped moving, for example
    because their worker was stopped mid-task. Processing is resumable, so a
    second run only does what is missing."""
    limit = utcnow() - timedelta(minutes=get_settings().stuck_processing_minutes)
    stuck = (
        (
            await session.execute(
                update(Meeting)
                .where(Meeting.status == MeetingStatus.PROCESSING, Meeting.updated_at < limit)
                .values(updated_at=utcnow())
                .returning(Meeting.id)
            )
        )
        .scalars()
        .all()
    )
    await session.commit()
    for meeting_id in stuck:
        log.warning("meeting %s was stuck in processing; queued again", meeting_id)
        on_ended(meeting_id)


def _failure_reason(bot: Bot) -> str:
    for event in reversed(bot.events):
        for code in (event.sub_type, event.type):
            if code in _EVENT_REASONS:
                return _EVENT_REASONS[code]
    return "Bot xato bilan to'xtadi"


def _first_event_time(bot: Bot, event_type: str) -> datetime | None:
    for event in bot.events:
        if event.type == event_type:
            return datetime.fromisoformat(event.created_at.replace("Z", "+00:00"))
    return None


def live_participants(events: list[ParticipantEvent]) -> list[dict[str, object]]:
    """Who is in the meeting now and who is speaking, from the event history."""
    present: dict[str, dict[str, object]] = {}
    for event in sorted(events, key=lambda e: e.timestamp_ms):
        uid = event.participant_uuid
        if event.event_type == "leave":
            present.pop(uid, None)
            continue
        entry = present.setdefault(uid, {"name": event.participant_name, "speaking": False})
        if event.event_type == "speech_start":
            entry["speaking"] = True
        elif event.event_type == "speech_stop":
            entry["speaking"] = False
    return list(present.values())
