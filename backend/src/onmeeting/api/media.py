"""Streams stored audio and video with HTTP byte ranges, so players can seek.
Access is by a short-lived signed link from `GET .../meetings/{id}/media/{kind}`."""

import re

from fastapi import APIRouter, Header, Response
from fastapi.responses import StreamingResponse

from onmeeting.core import storage
from onmeeting.core.security import decode_media_token

router = APIRouter(tags=["media"])

_RANGE = re.compile(r"bytes=(\d*)-(\d*)")


@router.get("/api/media/{token}")
async def stream_media(
    token: str, range_header: str | None = Header(None, alias="Range")
) -> Response:
    key, content_type = decode_media_token(token)
    size = await storage.size_of(key)
    headers = {"Accept-Ranges": "bytes", "Cache-Control": "private, max-age=3600"}

    match = _RANGE.fullmatch(range_header.strip()) if range_header else None
    if match is None or size == 0:
        return StreamingResponse(
            storage.iter_range(key, 0, size),
            media_type=content_type,
            headers={**headers, "Content-Length": str(size)},
        )

    first, last = match.groups()
    if first:
        start = int(first)
        end = min(int(last), size - 1) if last else size - 1
    else:  # a suffix range: the last N bytes
        start = max(0, size - int(last or 0))
        end = size - 1
    if start > end or start >= size:
        return Response(status_code=416, headers={"Content-Range": f"bytes */{size}"})
    length = end - start + 1
    return StreamingResponse(
        storage.iter_range(key, start, length),
        status_code=206,
        media_type=content_type,
        headers={
            **headers,
            "Content-Range": f"bytes {start}-{end}/{size}",
            "Content-Length": str(length),
        },
    )
