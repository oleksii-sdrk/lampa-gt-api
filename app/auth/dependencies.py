from typing import Annotated
from uuid import UUID

from fastapi import Depends, Path, Security
from fastapi.security import APIKeyCookie
from supabase import AuthApiError

from app.auth.schemas import AuthCookies
from app.auth.service import AuthService
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.supabase import SupabaseClientDep
from app.users.dependencies import UserServiceDep
from app.users.model import UserRole


def make_auth_service(supabase: SupabaseClientDep) -> AuthService:
    return AuthService(supabase)


type AuthServiceDep = Annotated[AuthService, Depends(make_auth_service)]


access_cookie_schema = APIKeyCookie(
    name=AuthCookies.ACCESS_TOKEN,
    auto_error=False,
)


async def get_current_user_id(
    token: Annotated[str | None, Security(access_cookie_schema)],
    supabase: SupabaseClientDep,
) -> UUID:
    if token is None:
        raise UnauthorizedError()

    try:
        response = await supabase.auth.get_user(token)
    except AuthApiError as err:
        raise UnauthorizedError() from err

    if response is None:
        raise UnauthorizedError()

    return UUID(response.user.id)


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
