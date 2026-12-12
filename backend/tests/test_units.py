"""Pure logic tests: no database, no network, no paid AI calls."""

import base64
import hashlib
import hmac
import json

import httpx
import pytest
import respx

from onmeeting.integrations.attendee import (
    AttendeeClient,
    ParticipantEvent,
    detect_platform,
    verify_webhook_signature,
)
from onmeeting.integrations.zehn import ZehnClient, ZehnError, split_for_speech
from onmeeting.models import TranscriptSegment
from onmeeting.services.audio import plan_cuts
from onmeeting.services.chat import guess_language
from onmeeting.services.findings import checked_findings, verify
from onmeeting.services.knowledge import split_text
from onmeeting.services.speakers import SpeakingInterval, assign_speakers, speech_intervals


def _sign(payload: dict, secret: str) -> str:
    body = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    digest = hmac.new(base64.b64decode(secret), body.encode(), hashlib.sha256).digest()
    return base64.b64encode(digest).decode()


def test_webhook_signature_accepts_attendee_signature_and_rejects_others():
    secret = base64.b64encode(b"project-secret").decode()
    payload = {"bot_id": "bot_1", "trigger": "bot.state_change", "data": {"new_state": "ended"}}
    assert verify_webhook_signature(payload, _sign(payload, secret), secret)
    assert not verify_webhook_signature(payload, None, secret)
    tampered = {**payload, "bot_id": "bot_2"}
    assert not verify_webhook_signature(tampered, _sign(payload, secret), secret)


@pytest.mark.parametrize(
    ("url", "platform"),
    [
        ("https://meet.google.com/abc-defg-hij", "google_meet"),
        ("https://us02web.zoom.us/j/123?pwd=x", "zoom"),
        ("https://teams.microsoft.com/l/meetup-join/x", "teams"),
        ("https://example.com/room", "other"),
    ],
)
def test_detect_platform(url, platform):
    assert detect_platform(url) == platform


def test_speech_events_become_intervals_relative_to_recording_start():
    events = [
        ParticipantEvent(
            participant_name="Ali",
            participant_uuid="a",
            event_type="speech_start",
            timestamp_ms=10_000,
        ),
        ParticipantEvent(
            participant_name="Ali",
            participant_uuid="a",
            event_type="speech_stop",
            timestamp_ms=14_000,
        ),
        ParticipantEvent(
            participant_name="Dilnoza",
            participant_uuid="d",
            event_type="speech_start",
            timestamp_ms=15_000,
        ),
    ]
    intervals = speech_intervals(events, recording_start_ms=9_000)
    assert intervals[0] == SpeakingInterval("Ali", 1_000, 5_000)
    assert intervals[1].speaker == "Dilnoza" and intervals[1].start_ms == 6_000


def test_assign_speakers_picks_longest_overlap():
    segments = [
        TranscriptSegment(start_ms=0, end_ms=4_000, text="salom"),
        TranscriptSegment(start_ms=5_000, end_ms=9_000, text="rahmat"),
        TranscriptSegment(start_ms=20_000, end_ms=21_000, text="..."),
    ]
    intervals = [
        SpeakingInterval("Ali", 0, 4_500),
        SpeakingInterval("Dilnoza", 4_500, 10_000),
    ]
    assign_speakers(segments, intervals)
    assert [s.speaker for s in segments] == ["Ali", "Dilnoza", None]


def test_quote_verification_finds_the_segment():
    segments = [
        TranscriptSegment(
            start_ms=0, end_ms=3_000, text="Launch 5-dekabrga surildi.", speaker="Ali"
        ),
        TranscriptSegment(
            start_ms=3_000, end_ms=6_000, text="Dilnoza provayderga yozadi.", speaker="Dilnoza"
        ),
    ]
    ok = verify({"text": "Yozish", "quote": "dilnoza provayderga yozadi"}, segments)
    assert ok["verified"] and ok["start_ms"] == 3_000 and ok["speaker"] == "Dilnoza"
    bad = verify({"text": "To'qilgan", "quote": "bu gap aytilmagan edi"}, segments)
    assert not bad["verified"] and bad["start_ms"] is None


def testchecked_findings_drops_malformed_items():
    result = checked_findings(
        {
            "summary": " Qisqa xulosa ",
            "decisions": [{"text": "Qaror", "quote": "q"}, {"text": ""}, "string"],
            "action_items": "not a list",
        }
    )
    assert result == {
        "summary": "Qisqa xulosa",
        "decisions": [{"text": "Qaror", "quote": "q"}],
        "action_items": [],
    }
    with pytest.raises(ValueError):
        checked_findings({"summary": ""})


def test_plan_cuts_moves_cuts_into_pauses():
    cuts = plan_cuts(900.0, [(310.0, 312.0), (590.0, 600.0)], chunk_seconds=300)
    assert cuts == [311.0, 595.0]


def test_split_text_keeps_passages_bounded():
    text = " ".join(f"Gap raqami {i}." for i in range(400))
    passages = split_text(text, limit=500, overlap=50)
    assert len(passages) > 1
    assert all(len(p) <= 500 for p in passages)


def test_split_for_speech_respects_the_limit():
    text = "Birinchi gap. " * 600
    parts = split_for_speech(text, limit=4096)
    assert all(len(p) <= 4096 for p in parts)
    assert "".join(parts).replace(" ", "") == text.replace(" ", "")


@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("Привет, как дела у команды?", "ru"),
        ("The launch is moved to Friday and the team agreed.", "en"),
        ("Launch sanasi bo'yicha qaror qabul qilindi va bu muhim.", "uz"),
    ],
)
def test_guess_language(text, language):
    assert guess_language(text) == language


@respx.mock
async def test_zehn_client_retries_503_then_succeeds(monkeypatch):
    monkeypatch.setattr("onmeeting.integrations.zehn._RETRY_DELAYS", (0, 0, 0))
    route = respx.post("https://ai.test/v1/embeddings").mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(200, json={"data": [{"index": 0, "embedding": [0.1, 0.2]}]}),
        ]
    )
    async with ZehnClient("https://ai.test/v1", "key") as ai:
        assert await ai.embed(["salom"]) == [[0.1, 0.2]]
    assert route.call_count == 2


@respx.mock
async def test_zehn_client_reports_request_id_on_errors():
    respx.post("https://ai.test/v1/rerank").mock(
        return_value=httpx.Response(
            400,
            headers={"X-Request-Id": "req-42"},
            json={"error": {"message": "bad query", "type": "invalid_request_error"}},
        )
    )
    async with ZehnClient("https://ai.test/v1", "key") as ai:
        with pytest.raises(ZehnError) as error:
            await ai.rerank("q", ["d"], top_n=1)
    assert error.value.request_id == "req-42"


@respx.mock
async def test_attendee_create_bot_sends_audio_only_recording_without_transcription():
    route = respx.post("http://attendee.test/api/v1/bots").mock(
        return_value=httpx.Response(
            201,
            json={"id": "bot_1", "meeting_url": "https://meet.google.com/x", "state": "joining"},
        )
    )
    async with AttendeeClient("http://attendee.test", "token") as attendee:
        bot = await attendee.create_bot(
            "https://meet.google.com/x",
            bot_name="OnMeeting",
            deduplication_key="k",
            metadata={"meeting_id": "1"},
        )
    sent = json.loads(route.calls.last.request.content)
    assert bot.id == "bot_1"
    assert route.calls.last.request.headers["Authorization"] == "Token token"
    assert sent["recording_settings"]["format"] == "mp3"
    assert sent["transcription_settings"] == {"enabled": False}
    assert "webhooks" not in sent


@respx.mock
async def test_attendee_participant_events_follow_pagination():
    base = "http://attendee.test/api/v1/bots/bot_1/participant_events"
    event = {
        "participant_name": "Ali",
        "participant_uuid": "a",
        "event_type": "join",
        "timestamp_ms": 1,
    }
    route = respx.get(url__startswith=base).mock(
        side_effect=[
            httpx.Response(200, json={"results": [event], "next": f"{base}?cursor=2"}),
            httpx.Response(200, json={"results": [event], "next": None}),
        ]
    )
    async with AttendeeClient("http://attendee.test", "token") as attendee:
        events = await attendee.list_participant_events("bot_1")
    assert len(events) == 2
    assert route.calls.last.request.url.params["cursor"] == "2"
