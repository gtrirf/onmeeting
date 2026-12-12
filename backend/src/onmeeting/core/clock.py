"""Local time for people-facing text. Servers (and Docker containers) run in UTC,
so titles and chat dates use the configured time zone instead."""

from datetime import datetime
from zoneinfo import ZoneInfo

from onmeeting.core.config import get_settings

WEEKDAYS = ("dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba")


def local_now() -> datetime:
    return datetime.now(ZoneInfo(get_settings().timezone))


def local_time(moment: datetime) -> str:
    """'2026-12-01 13:01, seshanba' in the configured time zone."""
    local = moment.astimezone(ZoneInfo(get_settings().timezone))
    return f"{local:%Y-%m-%d %H:%M}, {WEEKDAYS[local.weekday()]}"


def default_title(prefix: str) -> str:
    return f"{prefix} {local_now():%d.%m.%Y %H:%M}"
