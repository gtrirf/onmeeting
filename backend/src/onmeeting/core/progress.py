"""The current processing step of a meeting, kept in Redis so the web app can
show live progress without a database column."""

import redis.asyncio as redis

from onmeeting.core.config import get_settings

_TTL_SECONDS = 6 * 3600


def _key(meeting_id: int) -> str:
    return f"onmeeting:meeting:{meeting_id}:step"


async def set_step(meeting_id: int, step: str) -> None:
    async with redis.from_url(get_settings().redis_url) as client:
        await client.set(_key(meeting_id), step, ex=_TTL_SECONDS)


async def get_step(meeting_id: int) -> str | None:
    async with redis.from_url(get_settings().redis_url, decode_responses=True) as client:
        return await client.get(_key(meeting_id))
