from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from uuid import UUID

import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import settings

hasher = PasswordHasher(type=Type.ID)
_dummy = hasher.hash(token_urlsafe(32))
ALGORITHM = "HS256"


def verify(encoded: str | None, password: str) -> bool:
    try:
        return hasher.verify(encoded or _dummy, password) and encoded is not None
    except (InvalidHashError, VerificationError):
        return False


def issue(user_id: UUID) -> str:
    config = settings()
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=15),
         "iss": config.issuer, "aud": config.audience},
        config.jwt_secret.get_secret_value(), algorithm=ALGORITHM,
    )


def subject(token: str) -> UUID:
    config = settings()
    claims = jwt.decode(
        token, config.jwt_secret.get_secret_value(), algorithms=[ALGORITHM],
        issuer=config.issuer, audience=config.audience,
        options={"require": ["sub", "iat", "exp", "iss", "aud"]},
    )
    return UUID(claims["sub"])
