"""Object storage (MinIO / S3) access.

The MinIO client is synchronous, so each call runs in a worker thread.
"""

import asyncio
import io
from functools import lru_cache
from pathlib import Path

from minio import Minio

from onmeeting.core.config import get_settings


@lru_cache
def _client() -> Minio:
    settings = get_settings()
    return Minio(
        settings.s3_endpoint,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key.get_secret_value(),
        secure=settings.s3_secure,
    )


def _bucket() -> str:
    return get_settings().s3_bucket


def ensure_bucket() -> None:
    client = _client()
    if not client.bucket_exists(_bucket()):
        client.make_bucket(_bucket())


async def put_bytes(key: str, data: bytes, content_type: str) -> None:
    await asyncio.to_thread(
        _client().put_object, _bucket(), key, io.BytesIO(data), len(data), content_type
    )


async def put_file(key: str, path: Path, content_type: str) -> None:
    await asyncio.to_thread(_client().fput_object, _bucket(), key, str(path), content_type)


async def get_bytes(key: str) -> bytes:
    def _read() -> bytes:
        response = _client().get_object(_bucket(), key)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    return await asyncio.to_thread(_read)


async def download_file(key: str, path: Path) -> None:
    await asyncio.to_thread(_client().fget_object, _bucket(), key, str(path))


async def delete(key: str) -> None:
    await asyncio.to_thread(_client().remove_object, _bucket(), key)
