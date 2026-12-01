"""Password hashing and access tokens."""

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from onmeeting.core.config import get_settings
from onmeeting.core.errors import Unauthorized

_hasher = PasswordHash.recommended()
_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _hasher.verify(password, password_hash)


def create_access_token(user_id: int) -> str:
    settings = get_settings()
    expires = datetime.now(UTC) + timedelta(minutes=settings.jwt_expires_minutes)
    payload = {"sub": str(user_id), "exp": expires}
    return jwt.encode(payload, settings.jwt_secret.get_secret_value(), algorithm=_ALGORITHM)


def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token, get_settings().jwt_secret.get_secret_value(), algorithms=[_ALGORITHM]
        )
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise Unauthorized("Token yaroqsiz yoki muddati tugagan") from exc


MEDIA_TOKEN_MINUTES = 120


def create_media_token(key: str, content_type: str) -> str:
    """A short-lived link token for one stored file. Audio and video elements
    cannot send the Authorization header, so the token goes in the URL."""
    expires = datetime.now(UTC) + timedelta(minutes=MEDIA_TOKEN_MINUTES)
    payload = {"aud": "media", "key": key, "type": content_type, "exp": expires}
    return jwt.encode(payload, get_settings().jwt_secret.get_secret_value(), algorithm=_ALGORITHM)


def decode_media_token(token: str) -> tuple[str, str]:
    try:
        payload = jwt.decode(
            token,
            get_settings().jwt_secret.get_secret_value(),
            algorithms=[_ALGORITHM],
            audience="media",
        )
        return str(payload["key"]), str(payload["type"])
    except (jwt.PyJWTError, KeyError) as exc:
        raise Unauthorized("Media havolasi yaroqsiz yoki muddati tugagan") from exc
