"""Audio preparation with ffmpeg (the binary ships with `imageio-ffmpeg`).

The AI server asks for recordings longer than about five minutes to be cut at
pauses, so a long meeting is split into pieces near every `chunk_seconds` mark,
each cut placed in the nearest silence.
"""

import asyncio
import itertools
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg

_DURATION = re.compile(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)")
_SILENCE_START = re.compile(r"silence_start: (-?\d+(?:\.\d+)?)")
_SILENCE_END = re.compile(r"silence_end: (\d+(?:\.\d+)?)")


@dataclass(frozen=True)
class AudioPiece:
    path: Path
    offset_seconds: float


class AudioError(RuntimeError):
    pass


async def _ffmpeg(*args: str) -> str:
    """Run ffmpeg and return its log (stderr)."""
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", *args]
    result = await asyncio.to_thread(
        subprocess.run, command, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if result.returncode != 0:
        raise AudioError(result.stderr[-500:])
    return result.stderr


async def normalize(source: Path, destination: Path) -> None:
    """Mono 16 kHz MP3: what speech models need, and small enough to send."""
    await _ffmpeg(
        "-y", "-i", str(source), "-ac", "1", "-ar", "16000", "-b:a", "48k", str(destination)
    )


async def duration_seconds(path: Path) -> float:
    log = await _ffmpeg("-i", str(path), "-f", "null", "-")
    match = _DURATION.search(log)
    if not match:
        raise AudioError("Audio davomiyligini aniqlab bo'lmadi")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


async def has_video(path: Path) -> bool:
    """Whether the file holds a real video stream (cover art does not count)."""
    log = await _ffmpeg("-i", str(path), "-f", "null", "-t", "0.1", "-")
    return any("Video:" in line and "attached pic" not in line for line in log.splitlines())


async def silences(path: Path) -> list[tuple[float, float]]:
    log = await _ffmpeg(
        "-i", str(path), "-af", "silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"
    )
    starts = [float(x) for x in _SILENCE_START.findall(log)]
    ends = [float(x) for x in _SILENCE_END.findall(log)]
    return list(zip(starts, ends, strict=False))


def plan_cuts(
    duration: float, quiet: list[tuple[float, float]], chunk_seconds: int, window: float = 30.0
) -> list[float]:
    """Cut points near every `chunk_seconds` mark, moved into the closest pause."""
    cuts: list[float] = []
    mark = float(chunk_seconds)
    while mark < duration - window:
        middles = [(s + e) / 2 for s, e in quiet if abs((s + e) / 2 - mark) <= window]
        cut = min(middles, key=lambda m: abs(m - mark)) if middles else mark
        cuts.append(cut)
        mark = cut + chunk_seconds
    return cuts


async def split(path: Path, workdir: Path, chunk_seconds: int) -> list[AudioPiece]:
    duration = await duration_seconds(path)
    if duration <= chunk_seconds + 30:
        return [AudioPiece(path, 0.0)]
    cuts = plan_cuts(duration, await silences(path), chunk_seconds)
    bounds = [0.0, *cuts, duration]
    pieces: list[AudioPiece] = []
    for index, (start, end) in enumerate(itertools.pairwise(bounds)):
        piece = workdir / f"piece_{index:03d}.mp3"
        await _ffmpeg(
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(path),
            "-t",
            f"{end - start:.3f}",
            "-c",
            "copy",
            str(piece),
        )
        pieces.append(AudioPiece(piece, start))
    return pieces
