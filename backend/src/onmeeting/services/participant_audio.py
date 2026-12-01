"""Per-participant audio from Attendee's realtime websocket.

Attendee streams each participant's voice separately (16-bit mono PCM, base64)
while the meeting runs. Each participant's audio is collected and cut into
pieces at pauses (or every ~20 seconds, as the AI server recommends for live
speech); each piece is stored as a WAV file named by its start time:

    meetings/<id>/participants/<participant_uuid>/<start_epoch_ms>.wav

After the meeting the graph transcribes every piece on its own, so each line of
the transcript belongs to exactly one participant.
"""

import base64
import hashlib
import hmac
import io
import logging
import math
import struct
import wave
from dataclasses import dataclass, field
from urllib.parse import quote, unquote

from onmeeting.core import storage
from onmeeting.core.config import get_settings

log = logging.getLogger(__name__)

PIECE_MAX_MS = 20_000
PAUSE_MS = 1_200
MIN_PIECE_MS = 600
SILENCE_RMS = 200  # 16-bit PCM; quieter pieces hold no speech


def stream_token(meeting_id: int) -> str:
    """Secret for the websocket URL, so only our bots can stream into a meeting."""
    key = get_settings().jwt_secret.get_secret_value().encode()
    return hmac.new(key, f"audio:{meeting_id}".encode(), hashlib.sha256).hexdigest()[:32]


def check_token(meeting_id: int, token: str) -> bool:
    return hmac.compare_digest(stream_token(meeting_id), token)


def prefix(meeting_id: int) -> str:
    return f"meetings/{meeting_id}/participants/"


@dataclass
class _Buffer:
    start_ms: int
    last_end_ms: int
    sample_rate: int
    pcm: bytearray = field(default_factory=bytearray)

    @property
    def duration_ms(self) -> int:
        return len(self.pcm) * 1000 // (2 * self.sample_rate)


def _rms(pcm: bytes) -> float:
    count = len(pcm) // 2
    if not count:
        return 0.0
    samples = struct.unpack(f"<{count}h", pcm[: count * 2])
    return math.sqrt(sum(s * s for s in samples) / count)


def _wav(pcm: bytes, sample_rate: int) -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(sample_rate)
        file.writeframes(pcm)
    return out.getvalue()


class ParticipantAudioCollector:
    """Collects one bot's per-participant stream for one meeting."""

    def __init__(self, meeting_id: int) -> None:
        self.meeting_id = meeting_id
        self._buffers: dict[str, _Buffer] = {}
        self.pieces = 0

    async def add(self, participant: str, chunk_b64: str, sample_rate: int, at_ms: int) -> None:
        pcm = base64.b64decode(chunk_b64)
        chunk_ms = len(pcm) * 1000 // (2 * sample_rate)
        buffer = self._buffers.get(participant)
        if buffer and at_ms - buffer.last_end_ms > PAUSE_MS:
            await self._flush(participant)
            buffer = None
        if buffer is None:
            buffer = self._buffers[participant] = _Buffer(at_ms, at_ms, sample_rate)
        buffer.pcm.extend(pcm)
        buffer.last_end_ms = at_ms + chunk_ms
        if buffer.duration_ms >= PIECE_MAX_MS:
            await self._flush(participant)

    async def close(self) -> None:
        for participant in list(self._buffers):
            await self._flush(participant)

    async def _flush(self, participant: str) -> None:
        buffer = self._buffers.pop(participant, None)
        if buffer is None or buffer.duration_ms < MIN_PIECE_MS or _rms(buffer.pcm) < SILENCE_RMS:
            return
        # Platform ids may contain "/" (Google Meet: spaces/<id>/devices/<n>).
        key = f"{prefix(self.meeting_id)}{quote(participant, safe='')}/{buffer.start_ms}.wav"
        await storage.put_bytes(key, _wav(bytes(buffer.pcm), buffer.sample_rate), "audio/wav")
        self.pieces += 1


@dataclass(frozen=True)
class StoredPiece:
    key: str
    participant_uuid: str
    start_epoch_ms: int


async def stored_pieces(meeting_id: int) -> list[StoredPiece]:
    root = prefix(meeting_id)
    pieces = []
    for key in await storage.list_keys(root):
        participant, _, name = key.removeprefix(root).rpartition("/")
        stem, _, ext = name.partition(".")
        if participant and ext == "wav" and stem.isdigit():
            pieces.append(StoredPiece(key, unquote(participant), int(stem)))
    return sorted(pieces, key=lambda p: p.start_epoch_ms)
