"""Meeting Intelligence graph (LangGraph).

    fetch_recording -> save_participants -> transcribe -> index_transcript -> propose_findings
        -> verify_findings --(quotes not found, attempts left)--> propose_findings
                           \\-> save_findings -> speak_summary -> finish

State is checkpointed in PostgreSQL after every node (thread `meeting-<id>`), so a
run that failed or whose worker stopped continues from the node that did not
finish. OnMeeting's own tables stay the source of truth: every node also checks
whether its result is already stored and skips the work if so.
"""

import asyncio
import logging
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, TypedDict

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from sqlalchemy import delete, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from onmeeting.core import progress, storage
from onmeeting.core.config import get_settings
from onmeeting.integrations.attendee import AttendeeClient
from onmeeting.integrations.zehn import ZehnClient
from onmeeting.models import (
    Chunk,
    Meeting,
    MeetingParticipant,
    MeetingStatus,
    MeetingSummary,
    TranscriptSegment,
)
from onmeeting.services import audio, findings, participant_audio, speakers
from onmeeting.services.chat import plain_text
from onmeeting.services.knowledge import replace_chunks, transcript_passages

log = logging.getLogger(__name__)

MAX_FINDING_ATTEMPTS = 2


class MeetingState(TypedDict, total=False):
    meeting_id: int
    language: str
    findings: dict[str, Any]
    unfound_quotes: list[str]
    attempts: int


@dataclass
class MeetingContext:
    session: AsyncSession
    ai: ZehnClient
    attendee: AttendeeClient
    workdir: Path


Rt = Runtime[MeetingContext]


async def _meeting(state: MeetingState, runtime: Rt, step: str) -> Meeting:
    await progress.set_step(state["meeting_id"], step)
    meeting = await runtime.context.session.get(Meeting, state["meeting_id"])
    if meeting is None:
        raise RuntimeError("Meeting topilmadi")
    return meeting


async def _segments(session: AsyncSession, meeting_id: int) -> list[TranscriptSegment]:
    return list(
        await session.scalars(
            select(TranscriptSegment)
            .where(TranscriptSegment.meeting_id == meeting_id)
            .order_by(TranscriptSegment.position)
        )
    )


async def _summary(session: AsyncSession, meeting_id: int) -> MeetingSummary | None:
    return await session.scalar(
        select(MeetingSummary).where(MeetingSummary.meeting_id == meeting_id)
    )


# Nodes ---------------------------------------------------------------------------


async def fetch_recording(state: MeetingState, runtime: Rt) -> MeetingState:
    """Bot meetings: download the recording from Attendee into object storage.
    Microphone recordings were stored at upload and skip this."""
    meeting = await _meeting(state, runtime, "fetch_recording")
    if meeting.recording_key:
        return {}
    if meeting.bot_id is None:
        raise RuntimeError("Meeting yozuvi yo'q")
    recording = await runtime.context.attendee.get_recording(meeting.bot_id)
    local = runtime.context.workdir / "recording.mp3"
    await runtime.context.attendee.download(recording.url, local)
    key = f"meetings/{meeting.id}/recording.mp3"
    await storage.put_file(key, local, "audio/mpeg")
    meeting.recording_key = key
    await runtime.context.session.commit()
    return {}


async def save_participants(state: MeetingState, runtime: Rt) -> MeetingState:
    """Bot meetings: keep who attended (names from the platform via Attendee)."""
    meeting = await _meeting(state, runtime, "save_participants")
    if meeting.bot_id is None:
        return {}
    attendee, session = runtime.context.attendee, runtime.context.session
    rows = speakers.attendance(
        await attendee.list_participants(meeting.bot_id),
        await attendee.list_participant_events(meeting.bot_id),
    )
    await session.execute(
        delete(MeetingParticipant).where(MeetingParticipant.meeting_id == meeting.id)
    )
    session.add_all(
        MeetingParticipant(
            meeting_id=meeting.id,
            platform_uuid=row.platform_uuid,
            name=row.name,
            is_host=row.is_host,
            joined_at=_from_epoch_ms(row.joined_ms),
            left_at=_from_epoch_ms(row.left_ms),
            speaking_ms=row.speaking_ms,
        )
        for row in rows
    )
    await session.commit()
    return {}


def _from_epoch_ms(ms: int | None) -> datetime | None:
    return datetime.fromtimestamp(ms / 1000, UTC) if ms is not None else None


async def transcribe(state: MeetingState, runtime: Rt) -> MeetingState:
    """Speech to text. With per-participant audio each piece is one person's
    voice, so every line has its speaker for certain; otherwise the mixed
    recording is transcribed and speakers are matched afterwards."""
    meeting = await _meeting(state, runtime, "transcribe")
    session = runtime.context.session
    if await session.scalar(select(exists().where(TranscriptSegment.meeting_id == meeting.id))):
        return {"language": findings.known_language(state.get("language") or meeting.stt_language)}

    pieces = await participant_audio.stored_pieces(meeting.id)
    if pieces and meeting.bot_id:
        segments, detected = await _participant_segments(runtime, meeting, pieces)
    else:
        segments, detected = await _mixed_segments(runtime, meeting)
    if not segments:
        raise RuntimeError("Yozuvda nutq topilmadi")

    for position, segment in enumerate(segments):
        segment.position = position
    session.add_all(segments)
    await session.commit()
    chosen = meeting.stt_language if meeting.stt_language != "auto" else detected
    return {"language": findings.known_language(chosen)}


async def _participant_segments(
    runtime: Rt, meeting: Meeting, pieces: list[participant_audio.StoredPiece]
) -> tuple[list[TranscriptSegment], str | None]:
    assert meeting.bot_id is not None
    attendee, ai = runtime.context.attendee, runtime.context.ai
    recording = await attendee.get_recording(meeting.bot_id)
    names = {
        e.participant_uuid: e.participant_name
        for e in await attendee.list_participant_events(meeting.bot_id)
    }
    names |= {p.uuid: p.name for p in await attendee.list_participants(meeting.bot_id)}

    async def run(piece: participant_audio.StoredPiece) -> list[TranscriptSegment]:
        data = await storage.get_bytes(piece.key)
        result = await ai.transcribe(data, "piece.wav", language=meeting.stt_language)
        offset_ms = piece.start_epoch_ms - recording.start_timestamp_ms
        speaker = names.get(piece.participant_uuid, "Ishtirokchi")
        return [
            TranscriptSegment(
                meeting_id=meeting.id,
                speaker=speaker,
                start_ms=max(0, offset_ms + int(seg.start * 1000)),
                end_ms=max(0, offset_ms + int(seg.end * 1000)),
                text=text,
            )
            for seg in result.segments
            if (text := seg.text.strip())
        ], result.language

    results = await asyncio.gather(*(run(p) for p in pieces))
    segments = sorted((s for found, _ in results for s in found), key=lambda s: s.start_ms)
    detected = next((lang for _, lang in results if lang), None)
    return segments, detected


async def _mixed_segments(
    runtime: Rt, meeting: Meeting
) -> tuple[list[TranscriptSegment], str | None]:
    """One mixed recording: speech to text with word times, then each word gets
    the speaker talking at that moment (platform names for bot meetings, voice
    diarization over the whole recording for microphone recordings)."""
    assert meeting.recording_key is not None
    ai, workdir = runtime.context.ai, runtime.context.workdir
    local = workdir / Path(meeting.recording_key).name
    if not local.exists():
        await storage.download_file(meeting.recording_key, local)
    normalized = workdir / "normalized.mp3"
    await audio.normalize(local, normalized)
    pieces = await audio.split(normalized, workdir, get_settings().stt_chunk_seconds)
    results = await asyncio.gather(
        *(
            ai.transcribe(p.path.read_bytes(), p.path.name, language=meeting.stt_language)
            for p in pieces
        )
    )
    detected = next((r.language for r in results if r.language), None)

    words: list[speakers.TimedWord] = []
    segments: list[TranscriptSegment] = []
    for piece, result in zip(pieces, results, strict=True):
        offset_ms = int(piece.offset_seconds * 1000)
        words.extend(
            speakers.TimedWord(
                w.word.strip(), offset_ms + int(w.start * 1000), offset_ms + int(w.end * 1000)
            )
            for w in result.words or []
            if w.word.strip()
        )
        segments.extend(
            TranscriptSegment(
                meeting_id=meeting.id,
                start_ms=offset_ms + int(seg.start * 1000),
                end_ms=offset_ms + int(seg.end * 1000),
                text=text,
            )
            for seg in result.segments
            if (text := seg.text.strip())
        )
    if not segments:
        return [], detected

    intervals = (
        await speakers.platform_intervals(runtime.context.attendee, meeting.bot_id)
        if meeting.bot_id
        else []
    )
    anonymous = not intervals
    if anonymous:
        intervals = await speakers.diarized_intervals(ai, normalized)

    if words:
        return speakers.lines_from_words(meeting.id, words, intervals, relabel=anonymous), detected
    # No word times from the model: fall back to one speaker per segment.
    speakers.assign_speakers(segments, intervals)
    return segments, detected


async def index_transcript(state: MeetingState, runtime: Rt) -> MeetingState:
    meeting = await _meeting(state, runtime, "index_transcript")
    session = runtime.context.session
    if await session.scalar(select(exists().where(Chunk.meeting_id == meeting.id))):
        return {}
    await replace_chunks(
        session,
        runtime.context.ai,
        workspace_id=meeting.workspace_id,
        meeting_id=meeting.id,
        passages=transcript_passages(await _segments(session, meeting.id)),
    )
    await session.commit()
    return {}


async def propose_findings(state: MeetingState, runtime: Rt) -> MeetingState:
    meeting = await _meeting(state, runtime, "propose_findings")
    if await _summary(runtime.context.session, meeting.id):
        return {"findings": {}, "unfound_quotes": []}
    proposed = await findings.propose_findings(
        runtime.context.ai,
        meeting.title,
        await _segments(runtime.context.session, meeting.id),
        state["language"],
        state.get("unfound_quotes"),
    )
    return {"findings": proposed, "attempts": state.get("attempts", 0) + 1}


async def verify_findings(state: MeetingState, runtime: Rt) -> MeetingState:
    """Every decision and action item must quote the transcript word for word."""
    meeting = await _meeting(state, runtime, "verify_findings")
    proposed = state.get("findings") or {}
    if not proposed:
        return {"unfound_quotes": []}
    segments = await _segments(runtime.context.session, meeting.id)
    checked = {
        "summary": proposed["summary"],
        "decisions": [findings.verify(d, segments) for d in proposed["decisions"]],
        "action_items": [findings.verify(a, segments) for a in proposed["action_items"]],
    }
    unfound = [
        item["quote"]
        for item in (*checked["decisions"], *checked["action_items"])
        if not item["verified"]
    ]
    return {"findings": checked, "unfound_quotes": unfound}


def after_verify(state: MeetingState) -> Literal["propose_findings", "save_findings"]:
    if state.get("unfound_quotes") and state.get("attempts", 0) < MAX_FINDING_ATTEMPTS:
        return "propose_findings"
    return "save_findings"


async def save_findings(state: MeetingState, runtime: Rt) -> MeetingState:
    """Unverified findings left after the last attempt are kept, marked unverified."""
    meeting = await _meeting(state, runtime, "save_findings")
    checked = state.get("findings") or {}
    if checked and not await _summary(runtime.context.session, meeting.id):
        runtime.context.session.add(
            MeetingSummary(
                meeting_id=meeting.id,
                language=state["language"],
                summary=checked["summary"],
                decisions=checked["decisions"],
                action_items=checked["action_items"],
            )
        )
        await runtime.context.session.commit()
    return {}


async def speak_summary(state: MeetingState, runtime: Rt) -> MeetingState:
    meeting = await _meeting(state, runtime, "speak_summary")
    summary = await _summary(runtime.context.session, meeting.id)
    if summary is None or summary.audio_key:
        return {}
    speech = await runtime.context.ai.speak(
        plain_text(findings.spoken_summary(summary)), language=summary.language
    )
    key = f"meetings/{meeting.id}/summary.mp3"
    await storage.put_bytes(key, speech, "audio/mpeg")
    summary.audio_key = key
    await runtime.context.session.commit()
    return {}


async def finish(state: MeetingState, runtime: Rt) -> MeetingState:
    meeting = await _meeting(state, runtime, "finish")
    meeting.status = MeetingStatus.COMPLETED
    meeting.failure_reason = None
    await runtime.context.session.commit()
    return {}


def build_graph() -> StateGraph:
    graph = StateGraph(MeetingState, context_schema=MeetingContext)
    for node in (
        fetch_recording,
        save_participants,
        transcribe,
        index_transcript,
        propose_findings,
        verify_findings,
        save_findings,
        speak_summary,
        finish,
    ):
        graph.add_node(node.__name__, node)
    graph.add_edge(START, "fetch_recording")
    graph.add_edge("fetch_recording", "save_participants")
    graph.add_edge("save_participants", "transcribe")
    graph.add_edge("transcribe", "index_transcript")
    graph.add_edge("index_transcript", "propose_findings")
    graph.add_edge("propose_findings", "verify_findings")
    graph.add_conditional_edges("verify_findings", after_verify)
    graph.add_edge("save_findings", "speak_summary")
    graph.add_edge("speak_summary", "finish")
    graph.add_edge("finish", END)
    return graph


def checkpoint_url() -> str:
    """The checkpointer uses psycopg, so the SQLAlchemy driver suffix goes."""
    return get_settings().database_url.replace("postgresql+asyncpg://", "postgresql://")


async def run_meeting_graph(
    session: AsyncSession, ai: ZehnClient, attendee: AttendeeClient, meeting_id: int
) -> None:
    meeting = await session.get(Meeting, meeting_id)
    if meeting is None:
        return
    meeting.status = MeetingStatus.PROCESSING
    meeting.failure_reason = None
    await session.commit()

    config: Any = {"configurable": {"thread_id": f"meeting-{meeting_id}"}}
    async with AsyncPostgresSaver.from_conn_string(checkpoint_url()) as saver:
        await saver.setup()
        graph = build_graph().compile(checkpointer=saver)
        snapshot = await graph.aget_state(config)
        # Resume an unfinished run from its failed node; otherwise start fresh.
        start = None if snapshot.next else {"meeting_id": meeting_id, "attempts": 0}
        with tempfile.TemporaryDirectory(prefix=f"meeting-{meeting_id}-") as tmp:
            context = MeetingContext(session, ai, attendee, Path(tmp))
            try:
                await graph.ainvoke(start, config, context=context)
            except Exception as exc:
                log.exception("meeting %s processing failed", meeting_id)
                await session.rollback()
                meeting.status = MeetingStatus.FAILED
                meeting.failure_reason = f"Qayta ishlashda xato: {exc}"[:1000]
                await session.commit()
                await progress.set_step(meeting_id, "failed")
