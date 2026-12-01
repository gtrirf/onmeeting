"""Attendee meeting bot API (https://docs.attendee.dev).

Only the calls OnMeeting needs are wrapped here. Three ways to learn what a bot
is doing are supported:

* webhooks (`verify_webhook_signature`), when the API has a public HTTPS address;
* polling `get_bot`, used by the scheduler otherwise;
* fetching data after the meeting (`get_recording`, `list_participant_events`).
"""

import base64
import hashlib
import hmac
import json
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel

from onmeeting.core.config import get_settings
from onmeeting.core.errors import UpstreamError


class AttendeeError(UpstreamError):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.upstream_status = status_code


class BotEvent(BaseModel):
    type: str
    sub_type: str | None = None
    created_at: str


class Bot(BaseModel):
    id: str
    meeting_url: str
    state: str
    events: list[BotEvent] = []
    recording_state: str | None = None


class Recording(BaseModel):
    url: str
    start_timestamp_ms: int


class Participant(BaseModel):
    name: str
    uuid: str
    is_host: bool = False


class ParticipantEvent(BaseModel):
    participant_name: str
    participant_uuid: str
    event_type: str
    timestamp_ms: int


class AttendeeClient:
    def __init__(self, base_url: str, api_key: str, timeout: float = 30.0) -> None:
        self._http = httpx.AsyncClient(
            base_url=f"{base_url.rstrip('/')}/api/v1",
            headers={"Authorization": f"Token {api_key}", "Content-Type": "application/json"},
            timeout=timeout,
        )

    async def __aenter__(self) -> "AttendeeClient":
        return self

    async def __aexit__(self, *_: object) -> None:
        await self._http.aclose()

    async def create_bot(
        self,
        meeting_url: str,
        *,
        bot_name: str,
        deduplication_key: str,
        metadata: dict[str, str],
        webhook_url: str | None = None,
        per_participant_audio_url: str | None = None,
    ) -> Bot:
        """Send a bot into the meeting.

        The bot records MP3 audio only and records who speaks when. Attendee's own
        transcription stays off: OnMeeting transcribes with the company AI server.
        """
        payload: dict[str, Any] = {
            "meeting_url": meeting_url,
            "bot_name": bot_name,
            "deduplication_key": deduplication_key,
            "metadata": metadata,
            "recording_settings": {
                "format": "mp3",
                "record_participant_speech_start_stop_events": True,
            },
            "transcription_settings": {"enabled": False},
        }
        if webhook_url:
            payload["webhooks"] = [{"url": webhook_url, "triggers": ["bot.state_change"]}]
        if per_participant_audio_url:
            payload["websocket_settings"] = {
                "per_participant_audio": {"url": per_participant_audio_url, "sample_rate": 16000}
            }
        return Bot.model_validate(await self._request("POST", "/bots", json=payload))

    async def get_bot(self, bot_id: str) -> Bot:
        return Bot.model_validate(await self._request("GET", f"/bots/{bot_id}"))

    async def leave(self, bot_id: str) -> Bot:
        return Bot.model_validate(await self._request("POST", f"/bots/{bot_id}/leave"))

    async def get_recording(self, bot_id: str) -> Recording:
        return Recording.model_validate(await self._request("GET", f"/bots/{bot_id}/recording"))

    async def list_participant_events(self, bot_id: str) -> list[ParticipantEvent]:
        """All participant events, following cursor pagination."""
        events: list[ParticipantEvent] = []
        url: str | None = f"/bots/{bot_id}/participant_events"
        while url:
            page = await self._request("GET", url)
            events.extend(ParticipantEvent.model_validate(item) for item in page["results"])
            url = page.get("next")
        return events

    async def list_participants(self, bot_id: str) -> list[Participant]:
        """Everyone who was in the meeting, following cursor pagination."""
        participants: list[Participant] = []
        url: str | None = f"/bots/{bot_id}/participants"
        while url:
            page = await self._request("GET", url)
            participants.extend(Participant.model_validate(item) for item in page["results"])
            url = page.get("next")
        return participants

    async def delete_data(self, bot_id: str) -> None:
        await self._request("POST", f"/bots/{bot_id}/delete_data")

    async def download(self, url: str, destination: Path) -> None:
        """Download a recording from the pre-signed URL Attendee returned."""
        async with httpx.AsyncClient(timeout=300.0) as http, http.stream("GET", url) as resp:
            if resp.status_code != 200:
                raise AttendeeError("Yozuvni yuklab bo'lmadi", resp.status_code)
            with destination.open("wb") as file:
                async for chunk in resp.aiter_bytes():
                    file.write(chunk)

    async def _request(self, method: str, url: str, **kwargs: Any) -> Any:
        try:
            response = await self._http.request(method, url, **kwargs)
        except httpx.HTTPError as exc:
            raise AttendeeError(f"Attendee bilan aloqa yo'q: {exc}") from exc
        if response.status_code >= 400:
            raise AttendeeError(
                f"Attendee {response.status_code}: {response.text[:300]}", response.status_code
            )
        return response.json() if response.content else None


def attendee_client() -> AttendeeClient:
    settings = get_settings()
    return AttendeeClient(settings.attendee_base_url, settings.attendee_api_key.get_secret_value())


def verify_webhook_signature(payload: dict[str, Any], signature: str | None, secret: str) -> bool:
    """Check the `X-Webhook-Signature` header the way Attendee signs it:
    base64 HMAC-SHA256 over canonical JSON, keyed with the base64-decoded secret."""
    if not signature:
        return False
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    digest = hmac.new(base64.b64decode(secret), canonical.encode("utf-8"), hashlib.sha256).digest()
    return hmac.compare_digest(base64.b64encode(digest).decode("utf-8"), signature)


def detect_platform(meeting_url: str) -> str:
    url = meeting_url.lower()
    if "meet.google.com" in url:
        return "google_meet"
    if "zoom.us" in url or "zoomgov.com" in url:
        return "zoom"
    if "teams.microsoft.com" in url or "teams.live.com" in url:
        return "teams"
    return "other"
