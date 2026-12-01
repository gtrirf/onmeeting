"""Who spoke when.

Bot meetings use the platform's own speech start/stop events, which carry the
participants' display names (unverified labels). Microphone recordings have no
such events, so the AI server's diarization gives anonymous speakers.
"""

import logging
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from onmeeting.integrations.attendee import AttendeeClient, Participant, ParticipantEvent
from onmeeting.integrations.zehn import SpeakerTurn, ZehnClient
from onmeeting.models import TranscriptSegment

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class SpeakingInterval:
    speaker: str
    start_ms: int
    end_ms: int


async def platform_intervals(attendee: AttendeeClient, bot_id: str) -> list[SpeakingInterval]:
    try:
        recording = await attendee.get_recording(bot_id)
        events = await attendee.list_participant_events(bot_id)
    except Exception:
        log.warning("speech events unavailable for bot %s", bot_id, exc_info=True)
        return []
    return speech_intervals(events, recording.start_timestamp_ms)


def speech_intervals(
    events: list[ParticipantEvent], recording_start_ms: int
) -> list[SpeakingInterval]:
    open_since: dict[str, tuple[str, int]] = {}
    intervals: list[SpeakingInterval] = []
    for event in sorted(events, key=lambda e: e.timestamp_ms):
        at = event.timestamp_ms - recording_start_ms
        if event.event_type == "speech_start":
            open_since[event.participant_uuid] = (event.participant_name, at)
        elif event.event_type in ("speech_stop", "leave") and event.participant_uuid in open_since:
            name, start = open_since.pop(event.participant_uuid)
            intervals.append(SpeakingInterval(name, start, at))
    for name, start in open_since.values():
        intervals.append(SpeakingInterval(name, start, 2**31 - 1))
    return intervals


async def diarized_intervals(ai: ZehnClient, audio_file: Path) -> list[SpeakingInterval]:
    try:
        turns = await ai.diarize(audio_file.read_bytes(), audio_file.name)
    except Exception:
        log.warning("diarization failed", exc_info=True)
        return []
    return label_turns(turns)


def label_turns(turns: list[SpeakerTurn]) -> list[SpeakingInterval]:
    labels: dict[str, str] = {}
    for turn in turns:
        labels.setdefault(turn.speaker, f"Speaker {len(labels) + 1}")
    return [
        SpeakingInterval(labels[t.speaker], int(t.start * 1000), int(t.end * 1000)) for t in turns
    ]


def assign_speakers(segments: list[TranscriptSegment], intervals: list[SpeakingInterval]) -> None:
    """Give each segment the speaker who talked longest during it."""
    for segment in segments:
        overlap: dict[str, int] = defaultdict(int)
        for interval in intervals:
            shared = min(segment.end_ms, interval.end_ms) - max(segment.start_ms, interval.start_ms)
            if shared > 0:
                overlap[interval.speaker] += shared
        segment.speaker = max(overlap, key=overlap.__getitem__) if overlap else None


@dataclass(frozen=True)
class Attendance:
    platform_uuid: str
    name: str
    is_host: bool
    joined_ms: int | None
    left_ms: int | None
    speaking_ms: int


def attendance(participants: list[Participant], events: list[ParticipantEvent]) -> list[Attendance]:
    """Who attended, when they first joined and last left (epoch ms), and how long
    the platform reported them speaking."""
    joined: dict[str, int] = {}
    left: dict[str, int] = {}
    speaking: dict[str, int] = defaultdict(int)
    talking_since: dict[str, int] = {}
    names = {p.uuid: p.name for p in participants}
    for event in sorted(events, key=lambda e: e.timestamp_ms):
        uid = event.participant_uuid
        names.setdefault(uid, event.participant_name)
        if event.event_type == "join":
            joined.setdefault(uid, event.timestamp_ms)
        elif event.event_type == "leave":
            left[uid] = event.timestamp_ms
        elif event.event_type == "speech_start":
            talking_since[uid] = event.timestamp_ms
        elif event.event_type == "speech_stop" and uid in talking_since:
            speaking[uid] += event.timestamp_ms - talking_since.pop(uid)
    hosts = {p.uuid for p in participants if p.is_host}
    return [
        Attendance(uid, name, uid in hosts, joined.get(uid), left.get(uid), speaking[uid])
        for uid, name in names.items()
    ]


@dataclass(frozen=True)
class TimedWord:
    text: str
    start_ms: int
    end_ms: int


MAX_GAP_MS = 1_500
MAX_LINE_MS = 30_000


def _speaker_of(word: TimedWord, intervals: list[SpeakingInterval]) -> str | None:
    best, best_overlap = None, 0
    nearest, nearest_gap = None, 1_000  # a word just outside a turn still belongs to it
    for interval in intervals:
        overlap = min(word.end_ms, interval.end_ms) - max(word.start_ms, interval.start_ms)
        if overlap > best_overlap:
            best, best_overlap = interval.speaker, overlap
        gap = max(interval.start_ms - word.end_ms, word.start_ms - interval.end_ms)
        if 0 <= gap < nearest_gap:
            nearest, nearest_gap = interval.speaker, gap
    return best or nearest


def lines_from_words(
    meeting_id: int,
    words: list[TimedWord],
    intervals: list[SpeakingInterval],
    relabel: bool = False,
) -> list[TranscriptSegment]:
    """Give every word its speaker, then join consecutive words of one speaker
    into transcript lines (a new line also starts after a pause or 30 s).

    With `relabel`, anonymous speakers are renumbered in order of first speech,
    so the first voice heard is "Speaker 1"."""
    lines: list[TranscriptSegment] = []
    current: list[TimedWord] = []
    current_speaker: str | None = None

    def close() -> None:
        if current:
            lines.append(
                TranscriptSegment(
                    meeting_id=meeting_id,
                    speaker=current_speaker,
                    start_ms=current[0].start_ms,
                    end_ms=current[-1].end_ms,
                    text=" ".join(w.text for w in current),
                )
            )

    previous: str | None = None
    for word in join_word_parts(words):
        speaker = _speaker_of(word, intervals) or previous
        previous = speaker
        if current and (
            speaker != current_speaker
            or word.start_ms - current[-1].end_ms > MAX_GAP_MS
            or word.end_ms - current[0].start_ms > MAX_LINE_MS
        ):
            close()
            current = []
        if not current:
            current_speaker = speaker
        current.append(word)
    close()
    # Platform speech events are exact; only voice diarization slips on short bits.
    lines = _merge_lines(lines, absorb_blips=relabel)

    if relabel:
        names: dict[str, str] = {}
        for line in lines:
            if line.speaker:
                line.speaker = names.setdefault(line.speaker, f"Speaker {len(names) + 1}")
    return lines


_CONTINUATION = ("'", "ʻ", "‘", "’", "`", "-")


def join_word_parts(words: list[TimedWord]) -> list[TimedWord]:
    """The model splits some Uzbek words at the apostrophe or hyphen ("yo" + "'q",
    "5" + "-1"); glue such parts back onto the word before them."""
    joined: list[TimedWord] = []
    for word in sorted(words, key=lambda w: w.start_ms):
        if joined and (
            word.text.startswith(_CONTINUATION) or joined[-1].text.endswith(_CONTINUATION)
        ):
            last = joined[-1]
            joined[-1] = TimedWord(
                last.text + word.text, last.start_ms, max(last.end_ms, word.end_ms)
            )
        else:
            joined.append(word)
    return joined


BLIP_MS = 1_200


def _merge_lines(lines: list[TranscriptSegment], absorb_blips: bool) -> list[TranscriptSegment]:
    """Join consecutive lines of one speaker. With `absorb_blips`, a very short
    line between two lines of one speaker is taken as a diarization slip and
    merged into that speaker's line."""
    merged: list[TranscriptSegment] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if (
            absorb_blips
            and merged
            and i + 1 < len(lines)
            and line.end_ms - line.start_ms < BLIP_MS
            and merged[-1].speaker == lines[i + 1].speaker != line.speaker
        ):
            after = lines[i + 1]
            last = merged[-1]
            last.text = f"{last.text} {line.text} {after.text}"
            last.end_ms = after.end_ms
            i += 2
            continue
        if (
            merged
            and merged[-1].speaker == line.speaker
            and line.start_ms - merged[-1].end_ms <= MAX_GAP_MS
        ):
            merged[-1].text = f"{merged[-1].text} {line.text}"
            merged[-1].end_ms = line.end_ms
        else:
            merged.append(line)
        i += 1
    return merged
