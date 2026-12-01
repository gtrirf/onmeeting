"""All ORM models, imported here so Alembic sees every table."""

from onmeeting.models.identity import Member, User, Workspace
from onmeeting.models.knowledge import (
    EMBEDDING_DIM,
    Chat,
    ChatMessage,
    Chunk,
    Document,
    DocumentStatus,
)
from onmeeting.models.meeting import (
    Meeting,
    MeetingParticipant,
    MeetingStatus,
    MeetingSummary,
    TranscriptSegment,
)

__all__ = [
    "EMBEDDING_DIM",
    "Chat",
    "ChatMessage",
    "Chunk",
    "Document",
    "DocumentStatus",
    "Meeting",
    "MeetingParticipant",
    "MeetingStatus",
    "MeetingSummary",
    "Member",
    "TranscriptSegment",
    "User",
    "Workspace",
]
