from typing import Annotated
from uuid import UUID

from fastapi import Depends, Path, Security
from fastapi.security import APIKeyCookie

from app.auth.schemas import AuthCookies
from app.auth.service import AuthService
from app.core.dependencies import SettingsDep
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.security.tokens import AuthTokenEnum, decode_token
from app.session.dependencies import SessionServiceDep
from app.users.dependencies import UserServiceDep
from app.users.model import UserRole
from app.users.schemas import UserReadDTO


def make_auth_service(
    user_service: UserServiceDep,
    session_service: SessionServiceDep,
    settings: SettingsDep,
) -> AuthService:
    return AuthService(user_service, session_service, settings)


type AuthServiceDep = Annotated[AuthService, Depends(make_auth_service)]


access_cookie_schema = APIKeyCookie(
    name=AuthCookies.ACCESS_TOKEN,
    auto_error=False,
)


async def get_current_user_id(
    token: Annotated[str | None, Security(access_cookie_schema)],
) -> UUID:
    if token is None:
        raise UnauthorizedError()

    payload = decode_token(token, expected_type=AuthTokenEnum.ACCESS)
    sub = payload.get("sub", None)

    if sub is None:
        raise UnauthorizedError()

    return UUID(sub)


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]


async def get_current_user(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> UserReadDTO:
    user = await service.get_one(id=user_id)

    if user is None or not user.is_active:
        raise UnauthorizedError()

    return user


CurrentUser = Annotated[UserReadDTO, Depends(get_current_user)]


async def verify_admin(user: CurrentUser) -> UserReadDTO:
    if user.role != UserRole.ADMIN:
        raise ForbiddenError()

    return user


RequireAdmin = Annotated[UserReadDTO, Depends(verify_admin)]


async def verify_authorized(
    user_id: Annotated[UUID, Path()],
    current_user: CurrentUser,
) -> None:
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise ForbiddenError()
