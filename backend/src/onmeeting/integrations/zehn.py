"""Company AI server (zehn/api): speech to text, text to speech, language model,
embeddings and reranking.

Follows the server's guide: OpenAI-style routes, at most 4 calls at a time per
service (the language model, embeddings and reranking count as one), wait
`Retry-After` on 429, and retry 503/504 after 1, 2 and 4 seconds.
"""

import asyncio
import json
import logging
from collections.abc import Sequence
from typing import Any

import httpx
from pydantic import BaseModel

from onmeeting.core.config import get_settings
from onmeeting.core.errors import UpstreamError

log = logging.getLogger(__name__)

_RETRY_DELAYS = (1, 2, 4)
MAX_SPEECH_CHARS = 4096


class ZehnError(UpstreamError):
    def __init__(self, message: str, status_code: int | None = None, request_id: str | None = None):
        super().__init__(message)
        self.upstream_status = status_code
        self.request_id = request_id


class SttSegment(BaseModel):
    start: float
    end: float
    text: str
    speaker: str | None = None


class SttWord(BaseModel):
    word: str
    start: float
    end: float


class Transcription(BaseModel):
    language: str | None = None
    duration: float | None = None
    text: str
    segments: list[SttSegment] = []
    words: list[SttWord] | None = None


class SpeakerTurn(BaseModel):
    speaker: str
    start: float
    end: float


class RerankResult(BaseModel):
    index: int
    relevance_score: float


class ZehnClient:
    def __init__(self, base_url: str, api_key: str, max_concurrency: int = 4) -> None:
        self._http = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=httpx.Timeout(600.0, connect=15.0),
        )
        self._limits = {
            "stt": asyncio.Semaphore(max_concurrency),
            "tts": asyncio.Semaphore(max_concurrency),
            "llm": asyncio.Semaphore(max_concurrency),
        }
        self._settings = get_settings()

    async def __aenter__(self) -> "ZehnClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self._http.aclose()

    # Speech to text ---------------------------------------------------------

    async def transcribe(
        self, audio: bytes, filename: str, *, language: str = "auto", prompt: str | None = None
    ) -> Transcription:
        data: dict[str, Any] = {
            "model": self._settings.zehn_stt_model,
            "language": language,
            "response_format": "verbose_json",
            # Word times let speakers be matched word by word, not per long segment.
            "timestamp_granularities[]": ["segment", "word"],
        }
        if prompt:
            data["prompt"] = prompt
        body = await self._call(
            "stt",
            "POST",
            "/audio/transcriptions",
            data=data,
            files={"file": (filename, audio)},
            timeout=self._settings.stt_timeout_seconds,
        )
        return Transcription.model_validate(body)

    async def diarize(
        self, audio: bytes, filename: str, *, num_speakers: int | None = None
    ) -> list[SpeakerTurn]:
        data = {"num_speakers": str(num_speakers)} if num_speakers else {}
        body = await self._call(
            "stt",
            "POST",
            "/audio/diarizations",
            data=data,
            files={"file": (filename, audio)},
            timeout=self._settings.stt_timeout_seconds,
        )
        return [SpeakerTurn.model_validate(turn) for turn in body.get("turns", [])]

    # Text to speech ---------------------------------------------------------

    async def speak(self, text: str, *, language: str = "uz") -> bytes:
        """Speak a text of any length as one MP3, in parts of at most 4096 characters."""
        parts = split_for_speech(text)
        audio = [await self._speak_part(part, language) for part in parts]
        return b"".join(audio)

    async def _speak_part(self, text: str, language: str) -> bytes:
        payload = {
            "model": self._settings.zehn_tts_model,
            "input": text,
            "voice": self._settings.zehn_tts_voice,
            "response_format": "mp3",
            "language": language,
        }
        return await self._call("tts", "POST", "/audio/speech", json=payload, raw=True)

    # Language model ---------------------------------------------------------

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        max_tokens: int = 2048,
        json_schema: dict[str, Any] | None = None,
        reasoning_effort: str = "low",
    ) -> str:
        payload: dict[str, Any] = {
            "model": self._settings.zehn_llm_model,
            "messages": messages,
            "max_tokens": max_tokens,
            "reasoning_effort": reasoning_effort,
        }
        if json_schema:
            payload["response_format"] = {"type": "json_schema", "json_schema": json_schema}
        body = await self._call("llm", "POST", "/chat/completions", json=payload)
        choice = body["choices"][0]
        if choice.get("finish_reason") == "length":
            raise ZehnError("Model javobi max_tokens chegarasida kesildi")
        return choice["message"]["content"] or ""

    async def chat_json(
        self,
        messages: list[dict[str, str]],
        *,
        name: str,
        schema: dict[str, Any],
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        content = await self.chat(
            messages, max_tokens=max_tokens, json_schema={"name": name, "schema": schema}
        )
        try:
            result = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ZehnError("Model JSON qaytarmadi") from exc
        if not isinstance(result, dict):
            raise ZehnError("Model JSON obyekt qaytarmadi")
        return result

    # Embeddings and reranking -----------------------------------------------

    async def embed(self, texts: Sequence[str], batch_size: int = 32) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), batch_size):
            batch = list(texts[start : start + batch_size])
            body = await self._call(
                "llm",
                "POST",
                "/embeddings",
                json={"model": self._settings.zehn_embed_model, "input": batch},
            )
            items = sorted(body["data"], key=lambda item: item["index"])
            vectors.extend(item["embedding"] for item in items)
        return vectors

    async def rerank(self, query: str, documents: Sequence[str], top_n: int) -> list[RerankResult]:
        payload = {
            "model": self._settings.zehn_rerank_model,
            "query": query,
            "documents": list(documents),
            "top_n": top_n,
        }
        body = await self._call("llm", "POST", "/rerank", json=payload)
        return [RerankResult.model_validate(item) for item in body["results"]]

    # Transport --------------------------------------------------------------

    async def _call(
        self, service: str, method: str, url: str, *, raw: bool = False, **kwargs: Any
    ) -> Any:
        async with self._limits[service]:
            for attempt in range(len(_RETRY_DELAYS) + 1):
                try:
                    response = await self._http.request(method, url, **kwargs)
                except httpx.TransportError as exc:
                    if attempt == len(_RETRY_DELAYS):
                        raise ZehnError(f"AI server bilan aloqa yo'q: {exc}") from exc
                    await asyncio.sleep(_RETRY_DELAYS[attempt])
                    continue

                if response.status_code < 400:
                    return response.content if raw else response.json()

                retry_in = _retry_delay(response, attempt)
                if retry_in is None:
                    raise _error_from(response)
                log.warning(
                    "zehn %s %s -> %s, retry in %ss", method, url, response.status_code, retry_in
                )
                await asyncio.sleep(retry_in)
        raise AssertionError("unreachable")


def _retry_delay(response: httpx.Response, attempt: int) -> float | None:
    if attempt >= len(_RETRY_DELAYS):
        return None
    if response.status_code == 429:
        return float(response.headers.get("Retry-After", _RETRY_DELAYS[attempt]))
    if response.status_code in (503, 504):
        return _RETRY_DELAYS[attempt]
    return None


def _error_from(response: httpx.Response) -> ZehnError:
    request_id = response.headers.get("X-Request-Id")
    try:
        message = response.json()["error"]["message"]
    except (ValueError, KeyError, TypeError):
        message = response.text[:300]
    return ZehnError(
        f"AI server {response.status_code}: {message} (X-Request-Id: {request_id})",
        response.status_code,
        request_id,
    )


def split_for_speech(text: str, limit: int = MAX_SPEECH_CHARS) -> list[str]:
    """Split a text at sentence ends into parts no longer than `limit`."""
    parts: list[str] = []
    current = ""
    for sentence in _sentences(text):
        while len(sentence) > limit:  # a single overlong sentence
            parts.append(sentence[:limit])
            sentence = sentence[limit:]
        if len(current) + len(sentence) + 1 > limit and current:
            parts.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        parts.append(current)
    return parts


def _sentences(text: str) -> list[str]:
    sentences, start = [], 0
    for i, char in enumerate(text):
        if char in ".!?\n" and (i + 1 == len(text) or text[i + 1].isspace()):
            sentences.append(text[start : i + 1].strip())
            start = i + 1
    sentences.append(text[start:].strip())
    return [s for s in sentences if s]


def zehn_client() -> ZehnClient:
    settings = get_settings()
    return ZehnClient(
        settings.zehn_base_url,
        settings.company_llm.get_secret_value(),
        settings.zehn_max_concurrency,
    )
