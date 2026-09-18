from datetime import datetime
from enum import StrEnum
from uuid import UUID

import jwt

from app.core.config import settings
from app.core.schemas.base import BaseDTO


class AuthTokenEnum(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class AuthTokenPair(BaseDTO):
    access_token: str
    refresh_token: str


def _encode(
    *,
    user_id: UUID,
    token_type: AuthTokenEnum,
    issued_at: datetime,
    expires_at: datetime,
    jti: UUID | None = None,
) -> str:
    payload = {
        "sub": str(user_id),
        "type": token_type.value,
        "iat": issued_at,
        "exp": expires_at,
    }

    if jti is not None:
        payload["jti"] = str(jti)

    return jwt.encode(
        payload=payload,
        key=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def create_access_token(
    *, user_id: UUID, issued_at: datetime, expires_at: datetime
) -> str:
    return _encode(
        user_id=user_id,
        token_type=AuthTokenEnum.ACCESS,
        issued_at=issued_at,
        expires_at=expires_at,
    )


def create_refresh_token(
    *, user_id: UUID, jti: UUID, issued_at: datetime, expires_at: datetime
) -> str:
    return _encode(
        user_id=user_id,
        token_type=AuthTokenEnum.REFRESH,
        issued_at=issued_at,
        expires_at=expires_at,
        jti=jti,
    )


def decode_token(token: str, *, expected_type: AuthTokenEnum) -> dict:
    decoded = jwt.decode(
        token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
    )
    if decoded.get("type") != expected_type.value:
        raise jwt.InvalidTokenError("Unexpected token type")
    return decoded
