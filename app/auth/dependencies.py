from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, Path, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.users.dependencies import UserServiceDep
from app.users.model import UserRole

# Verifies Supabase-issued access tokens locally against the project's
# JWKS, instead of calling supabase.auth.get_user() over the network on
# every request. Requires the Supabase project to sign tokens with an
# asymmetric key (RS256/ES256) -- see Authentication > JWT Keys in the
# dashboard.
_ISSUER = f"{settings.supabase_url}/auth/v1"
_jwks_client = jwt.PyJWKClient(f"{_ISSUER}/.well-known/jwks.json")

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Security(bearer_scheme)
    ],
) -> UUID:
    if credentials is None:
        raise UnauthorizedError()

    token = credentials.credentials

    try:
        # get_signing_key_from_jwt does a blocking HTTP call on a cache
        # miss (first request, or key rotation) -- keep it off the event
        # loop even though the common case is served from cache.
        signing_key = await run_in_threadpool(
            _jwks_client.get_signing_key_from_jwt, token
        )
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=_ISSUER,
        )
    except jwt.PyJWTError as err:
        raise UnauthorizedError() from err

    return UUID(payload["sub"])


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]


async def verify_admin(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> UUID:
    profile = await service.get_one(id=user_id)

    if profile is None or profile.role != UserRole.ADMIN:
        raise ForbiddenError()

    return user_id


RequireAdmin = Annotated[UUID, Depends(verify_admin)]


async def verify_authorized(
    user_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserId,
    service: UserServiceDep,
) -> None:
    if current_user_id == user_id:
        return

    profile = await service.get_one(id=current_user_id)

    if profile is None or profile.role != UserRole.ADMIN:
        raise ForbiddenError()
