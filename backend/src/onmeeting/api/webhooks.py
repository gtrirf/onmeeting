"""Attendee webhooks (`bot.state_change`). Signed with the project's webhook
secret; anything unsigned or unknown is rejected or ignored."""

import json
import logging

from fastapi import APIRouter, Header, Request
from sqlalchemy import select

from onmeeting.api.deps import SessionDep
from onmeeting.core.config import get_settings
from onmeeting.core.errors import Forbidden, Unauthorized
from onmeeting.integrations.attendee import attendee_client, verify_webhook_signature
from onmeeting.models import Meeting
from onmeeting.services.meetings import apply_bot_state
from onmeeting.worker import queue_processing

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("/attendee")
async def attendee_webhook(
    request: Request,
    session: SessionDep,
    x_webhook_signature: str | None = Header(default=None),
) -> dict[str, str]:
    secret = get_settings().attendee_webhook_secret
    if secret is None or not secret.get_secret_value():
        raise Forbidden("Webhook qabul qilish sozlanmagan")
    payload = json.loads(await request.body())
    if not verify_webhook_signature(payload, x_webhook_signature, secret.get_secret_value()):
        raise Unauthorized("Webhook imzosi noto'g'ri")

    if payload.get("trigger") != "bot.state_change":
        return {"status": "ignored"}
    meeting = await session.scalar(select(Meeting).where(Meeting.bot_id == payload.get("bot_id")))
    if meeting is None:
        return {"status": "ignored"}

    # The webhook says that the state changed; the bot itself is the source of
    # truth, so read it rather than trusting the payload's order of arrival.
    async with attendee_client() as attendee:
        bot = await attendee.get_bot(payload["bot_id"])
    await apply_bot_state(session, meeting, bot, queue_processing)
    return {"status": "ok"}
