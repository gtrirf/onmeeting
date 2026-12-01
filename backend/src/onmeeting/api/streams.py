"""Realtime streams from Attendee bots: per-participant audio over a websocket."""

import asyncio
import logging

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status

from onmeeting.services.participant_audio import ParticipantAudioCollector, check_token

log = logging.getLogger(__name__)
router = APIRouter(tags=["streams"])


@router.websocket("/ws/attendee/audio/{meeting_id}")
async def attendee_audio(
    websocket: WebSocket, meeting_id: int, token: str = Query(default="")
) -> None:
    """Attendee connects here (wss://) and sends each participant's audio as
    `realtime_audio.per_participant` messages. The URL token proves the stream
    belongs to the bot we created for this meeting."""
    if not check_token(meeting_id, token):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    await websocket.accept()
    collector = ParticipantAudioCollector(meeting_id)
    log.info("meeting %s: per-participant audio stream connected", meeting_id)
    try:
        while True:
            message = await websocket.receive_json()
            if message.get("trigger") != "realtime_audio.per_participant":
                continue
            data = message.get("data") or {}
            await collector.add(
                str(data["participant_uuid"]),
                data["chunk"],
                int(data.get("sample_rate", 16000)),
                int(data["timestamp_ms"]),
            )
    except WebSocketDisconnect:
        pass
    except (KeyError, ValueError, TypeError):
        log.warning("meeting %s: malformed audio message", meeting_id, exc_info=True)
    finally:
        # Store what is still buffered even if this handler is being cancelled.
        await asyncio.shield(_finish(collector))


async def _finish(collector: ParticipantAudioCollector) -> None:
    await collector.close()
    log.info("meeting %s: stream closed, %s pieces stored", collector.meeting_id, collector.pieces)
