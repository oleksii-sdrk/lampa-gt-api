from typing import Annotated

from fastapi import APIRouter, Body, Depends, Request, Response, status

from app.auth.dependencies import AuthServiceDep
from app.auth.schemas import (
    AuthCookies,
    AuthTokenPair,
    CurrentUserDTO,
    LogoutOperationDTO,
    RefreshOperationDTO,
    SignInPayloadDTO,
    SignUpPayloadDTO,
)
from app.core.dependencies import SettingsDep
from app.core.exceptions import UnauthorizedError
from app.security.csrf import verify_csrf
from app.users.dependencies import UserServiceDep

# Access/refresh TTLs are no longer ours to configure (Supabase issues and
# expires these tokens itself, per the project's Auth settings) — cookies
# just carry whatever lifetime the token already has baked in via `exp`.
_ACCESS_COOKIE_MAX_AGE_SECONDS = 60 * 60
_REFRESH_COOKIE_MAX_AGE_SECONDS = 60 * 60 * 24 * 30


def _set_auth_cookies(
    response: Response,
    tokens: AuthTokenPair,
    config: SettingsDep,
) -> None:
    response.set_cookie(
        key=AuthCookies.ACCESS_TOKEN,
        value=tokens.access_token,
        secure=config.cookie_secure,
        max_age=_ACCESS_COOKIE_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        path="/",
    )

    response.set_cookie(
        key=AuthCookies.REFRESH_TOKEN,
        value=tokens.refresh_token,
        secure=config.cookie_secure,
        max_age=_REFRESH_COOKIE_MAX_AGE_SECONDS,
        httponly=True,
        samesite="strict",
        path="/auth",
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(key=AuthCookies.ACCESS_TOKEN, path="/")
    response.delete_cookie(key=AuthCookies.REFRESH_TOKEN, path="/auth")


auth_router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@auth_router.get("/csrf", status_code=status.HTTP_204_NO_CONTENT)
async def get_csrf_token() -> None:
    return None


@auth_router.post(
    "/signup",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
async def signup(
    body: Annotated[SignUpPayloadDTO, Body()],
    service: AuthServiceDep,
) -> None:
    await service.signup(payload=body)


@auth_router.post(
    "/signin",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_csrf)],
)
async def signin(
    body: Annotated[SignInPayloadDTO, Body()],
    auth_service: AuthServiceDep,
    user_service: UserServiceDep,
    response: Response,
    config: SettingsDep,
) -> CurrentUserDTO:
    result = await auth_service.signin(payload=body)

    _set_auth_cookies(response=response, tokens=result.tokens, config=config)

    profile = await user_service.get_one(id=result.user_id)
    return CurrentUserDTO(user_id=result.user_id, profile=profile)


@auth_router.post(
    "/refresh",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_csrf)],
)
async def refresh(
    request: Request,
    response: Response,
    service: AuthServiceDep,
    config: SettingsDep,
) -> None:
    raw_refresh_token = request.cookies.get(AuthCookies.REFRESH_TOKEN)

    if raw_refresh_token is None:
        raise UnauthorizedError()

    result = await service.refresh(
        payload=RefreshOperationDTO(refresh_token=raw_refresh_token)
    )

    _set_auth_cookies(response=response, tokens=result.tokens, config=config)


@auth_router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(verify_csrf)],
)
async def logout(
    request: Request,
    response: Response,
    service: AuthServiceDep,
) -> None:
    raw_access_token = request.cookies.get(AuthCookies.ACCESS_TOKEN)
    raw_refresh_token = request.cookies.get(AuthCookies.REFRESH_TOKEN)

    if raw_access_token is None or raw_refresh_token is None:
        raise UnauthorizedError()

    await service.logout(
        payload=LogoutOperationDTO(
            access_token=raw_access_token,
            refresh_token=raw_refresh_token,
        )
    )

    _clear_auth_cookies(response)
