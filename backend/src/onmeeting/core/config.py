"""Application settings, read from environment variables or a `.env` file."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "OnMeeting"
    log_level: str = "INFO"
    # Dates in chat answers ("today", "yesterday") use this time zone.
    timezone: str = "Asia/Tashkent"
    cors_origins: list[str] = ["http://localhost:5173"]
    # Public HTTPS address of this API. When set, Attendee pushes webhooks to it;
    # otherwise the scheduler polls bot state.
    public_base_url: str | None = None

    # Auth
    jwt_secret: SecretStr = SecretStr("change-me-in-env")
    jwt_expires_minutes: int = 60 * 24

    # Infrastructure
    database_url: str = "postgresql+asyncpg://onmeeting:onmeeting@localhost:5433/onmeeting"
    redis_url: str = "redis://localhost:6380/0"
    s3_endpoint: str = "localhost:9000"
    s3_access_key: str = "onmeeting"
    s3_secret_key: SecretStr = SecretStr("onmeeting-secret")
    s3_bucket: str = "onmeeting"
    s3_secure: bool = False

    # Attendee meeting bot
    attendee_base_url: str = "https://attendee.i37.uz"
    attendee_api_key: SecretStr = SecretStr("")
    attendee_webhook_secret: SecretStr | None = None
    bot_name: str = "OnMeeting yozuvchi"
    bot_poll_interval_seconds: int = 20

    # Company AI server (zehn/api)
    zehn_base_url: str = "https://api.zehnmind.com/v1"
    company_llm: SecretStr = SecretStr("")
    zehn_stt_model: str = "zehn-whisper"
    zehn_tts_model: str = "omnivoice"
    zehn_tts_voice: str = "default"
    zehn_llm_model: str = "glm-5.3-flash"
    zehn_embed_model: str = "zehn-embed"
    zehn_rerank_model: str = "zehn-rerank"
    zehn_max_concurrency: int = 4

    # Processing limits
    max_document_bytes: int = 25 * 1024 * 1024
    # Short pieces run in parallel (4 at a time) and each answers fast.
    stt_chunk_seconds: int = 120
    stt_timeout_seconds: int = 180
    # A meeting left in processing this long (e.g. its worker was stopped) is queued again.
    stuck_processing_minutes: int = 15
    summary_max_chars: int = 60_000
    retrieval_candidates: int = 30
    retrieval_top_n: int = 5
    rerank_min_score: float = 0.3


@lru_cache
def get_settings() -> Settings:
    return Settings()
