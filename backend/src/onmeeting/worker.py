"""Celery worker and scheduler.

    celery -A onmeeting.worker worker --loglevel=INFO
    celery -A onmeeting.worker beat --loglevel=INFO

Each task runs its async code in its own event loop with its own database
engine (`task_session`).
"""

import asyncio
from collections.abc import Coroutine
from typing import Any

from celery import Celery

from onmeeting.core.config import get_settings
from onmeeting.core.db import task_session
from onmeeting.core.logging import configure_logging
from onmeeting.graphs.meeting import run_meeting_graph
from onmeeting.integrations.attendee import attendee_client
from onmeeting.integrations.zehn import zehn_client
from onmeeting.models import Document
from onmeeting.services.documents import index_document as run_document_indexing
from onmeeting.services.meetings import poll_active_bots, requeue_stuck_processing

settings = get_settings()
configure_logging()

celery_app = Celery("onmeeting", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_default_queue="default",
    # The schedule is a fixed interval, so beat keeps it in memory instead of a
    # celerybeat-schedule file on disk.
    beat_scheduler="celery.beat:Scheduler",
    beat_schedule={
        "poll-active-bots": {
            "task": "onmeeting.poll_bots",
            "schedule": float(settings.bot_poll_interval_seconds),
        },
    },
)


def _run(coroutine: Coroutine[Any, Any, None]) -> None:
    # psycopg (the LangGraph checkpointer) needs a selector event loop on Windows.
    asyncio.run(coroutine, loop_factory=asyncio.SelectorEventLoop)


@celery_app.task(name="onmeeting.process_meeting")
def process_meeting(meeting_id: int) -> None:
    async def main() -> None:
        async with task_session() as session, zehn_client() as ai, attendee_client() as attendee:
            await run_meeting_graph(session, ai, attendee, meeting_id)

    _run(main())


@celery_app.task(name="onmeeting.index_document")
def index_document(document_id: int) -> None:
    async def main() -> None:
        async with task_session() as session, zehn_client() as ai:
            document = await session.get(Document, document_id)
            if document is not None:
                await run_document_indexing(session, ai, document)

    _run(main())


@celery_app.task(name="onmeeting.poll_bots", ignore_result=True)
def poll_bots() -> None:
    """Safety net beside webhooks, and the only source of bot state when the
    API has no public HTTPS address. Duplicate notices are harmless."""

    async def main() -> None:
        async with task_session() as session, attendee_client() as attendee:
            await poll_active_bots(session, attendee, queue_processing)
            await requeue_stuck_processing(session, queue_processing)

    _run(main())


def queue_processing(meeting_id: int) -> None:
    process_meeting.delay(meeting_id)


def queue_document(document_id: int) -> None:
    index_document.delay(document_id)
