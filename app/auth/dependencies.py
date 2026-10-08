import asyncio
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, Path, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.core.exceptions import ForbiddenError, UnauthenticatedError
from app.user_profiles.dependencies import UserProfileServiceDep
from app.user_profiles.exceptions import ProfileIncompleteError
from app.user_profiles.model import UserRole

# Verifies Supabase-issued access tokens locally against the project's
# JWKS, instead of calling supabase.auth.get_user() over the network on
# every request. Requires the Supabase project to sign tokens with an
# asymmetric key (RS256/ES256) -- see Authentication > JWT Keys in the
# dashboard.
_ISSUER = f"{settings.supabase_url}/auth/v1"
_jwks = jwt.PyJWKClient(f"{_ISSUER}/.well-known/jwks.json")

bearer_scheme = HTTPBearer(auto_error=False)

type HTTPAuthCredentialsDep = Annotated[
    HTTPAuthorizationCredentials | None,
    Security(bearer_scheme),
]


async def get_bearer_token(
    credentials: HTTPAuthCredentialsDep,
) -> str:
    if credentials is None:
        raise UnauthenticatedError()

    return credentials.credentials


type BearerTokenDep = Annotated[str, Depends(get_bearer_token)]


async def get_current_user_id(
    token: BearerTokenDep,
) -> UUID:
    try:
        # get_signing_key_from_jwt does a blocking HTTP call on a cache
        # miss (first request, or key rotation) -- keep it off the event
        # loop even though the common case is served from cache.
        signing_key = await asyncio.to_thread(
            _jwks.get_signing_key_from_jwt, token
        )

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=_ISSUER,
        )
    except jwt.PyJWTError as err:
        raise UnauthenticatedError() from err

    return UUID(payload["sub"])


type CurrentUserIdDep = Annotated[UUID, Depends(get_current_user_id)]


async def verify_admin(
    user_id: CurrentUserIdDep,
    service: UserProfileServiceDep,
) -> None:
    profile = await service.get_one(id=user_id)

    if profile.role != UserRole.ADMIN:
        raise ForbiddenError()


async def verify_profile_complete(
    user_id: CurrentUserIdDep,
    service: UserProfileServiceDep,
) -> None:
    profile = await service.get_one(id=user_id)

    if not profile.is_complete:
        raise ProfileIncompleteError()


async def verify_authorized(
    id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: UserProfileServiceDep,
) -> None:
    if current_user_id == id:
        return

    await verify_admin(user_id=current_user_id, service=service)
