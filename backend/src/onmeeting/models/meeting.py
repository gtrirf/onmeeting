"""Meetings and their outputs (`meetings`, `transcript_segments`, `meeting_summaries`)."""

from datetime import datetime
from enum import IntEnum
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from onmeeting.core.db import Base, CreatedAtMixin, IdMixin, utcnow


class MeetingStatus(IntEnum):
    JOINING = 1  # bot is created and joining
    WAITING_ROOM = 2  # bot waits to be admitted
    RECORDING = 3  # bot is in the meeting
    BOT_FINISHING = 4  # bot left; Attendee is preparing the recording
    PROCESSING = 5  # OnMeeting transcribes and summarizes
    COMPLETED = 6
    FAILED = 7

    @classmethod
    def bot_active(cls) -> tuple["MeetingStatus", ...]:
        return (cls.JOINING, cls.WAITING_ROOM, cls.RECORDING, cls.BOT_FINISHING)


class Meeting(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "meetings"

    workspace_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("workspace.id", ondelete="CASCADE"), index=True
    )
    created_by: Mapped[int] = mapped_column(BigInteger, ForeignKey("user.id"))
    title: Mapped[str] = mapped_column(String(300))
    meeting_url: Mapped[str | None] = mapped_column(Text)
    # "auto", "uz", "ru" or "en".
    stt_language: Mapped[str] = mapped_column(String(10), default="auto")
    status: Mapped[int] = mapped_column(BigInteger, default=MeetingStatus.JOINING)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    failure_reason: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
    # "google_meet", "zoom", "teams" or "other".
    platform: Mapped[str] = mapped_column(String(30))
    # Attendee bot id.
    bot_id: Mapped[str | None] = mapped_column(String(100), unique=True)
    # Object storage key of the downloaded recording.
    recording_key: Mapped[str | None] = mapped_column(String(500))


class TranscriptSegment(IdMixin, Base):
    __tablename__ = "transcript_segments"

    meeting_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("meetings.id", ondelete="CASCADE"), index=True
    )
    position: Mapped[int] = mapped_column(Integer)
    # Platform display name; an unverified label, not an identity.
    speaker: Mapped[str | None] = mapped_column(String(200))
    start_ms: Mapped[int] = mapped_column(Integer)
    end_ms: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)


class MeetingSummary(IdMixin, CreatedAtMixin, Base):
    __tablename__ = "meeting_summaries"

    meeting_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("meetings.id", ondelete="CASCADE"), unique=True
    )
    language: Mapped[str] = mapped_column(String(10))
    summary: Mapped[str] = mapped_column(Text)
    # [{"text", "quote", "start_ms", "verified"}]
    decisions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    # [{"text", "owner", "quote", "start_ms", "verified"}]
    action_items: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    # Object storage key of the spoken summary (MP3).
    audio_key: Mapped[str | None] = mapped_column(String(500))


class MeetingParticipant(IdMixin, Base):
    """Who attended a bot meeting, as the meeting platform reported it. Names are
    display names (unverified labels)."""

    __tablename__ = "meeting_participants"
    __table_args__ = (UniqueConstraint("meeting_id", "platform_uuid"),)

    meeting_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("meetings.id", ondelete="CASCADE"), index=True
    )
    # The participant's id on the platform (Attendee `uuid`).
    platform_uuid: Mapped[str] = mapped_column(String(300))
    name: Mapped[str] = mapped_column(String(200))
    is_host: Mapped[bool] = mapped_column(Boolean, default=False)
    joined_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    left_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Total time the platform reported this participant speaking.
    speaking_ms: Mapped[int] = mapped_column(Integer, default=0)
