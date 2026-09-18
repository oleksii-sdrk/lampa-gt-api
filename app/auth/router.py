from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.params import Body

from app.auth.dependencies import AuthServiceDep
from app.auth.schemas import (
    AuthCookies,
    LogoutOperationDTO,
    RefreshOperationDTO,
    SignInOperationDTO,
    SignInPayloadDTO,
    SignUpOperationDTO,
    SignUpPayloadDTO,
)
from app.core.dependencies import SettingsDep
from app.security.csrf import verify_csrf
from app.security.tokens import AuthTokenPair
from app.session.exceptions import SessionNotFoundError
from app.users.schemas import UserReadDTO


def _set_auth_cookies(
    response: Response,
    tokens: AuthTokenPair,
    config: SettingsDep,
) -> None:
    response.set_cookie(
        key=AuthCookies.ACCESS_TOKEN,
        value=tokens.access_token,
        secure=config.cookie_secure,
        max_age=config.access_token_ttl_seconds,
        httponly=True,
        samesite="lax",
        path="/",
    )

    response.set_cookie(
        key=AuthCookies.REFRESH_TOKEN,
        value=tokens.refresh_token,
        secure=config.cookie_secure,
        max_age=config.refresh_token_ttl_seconds,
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
) -> UUID:
    payload = SignUpOperationDTO.model_validate(body)

    return await service.signup(payload=payload)


@auth_router.post(
    "/signin",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_csrf)],
)
async def signin(
    body: Annotated[SignInPayloadDTO, Body()],
    service: AuthServiceDep,
    response: Response,
    request: Request,
    config: SettingsDep,
) -> UserReadDTO:
    user_agent = request.headers.get("user-agent", "Unknown")
    ip = request.headers.get(
        "x-forwarded-for", getattr(request.client, "host", "Unknown")
    )

    payload = SignInOperationDTO(
        **body.model_dump(),
        ip=ip,
        user_agent=user_agent,
    )
    result = await service.signin(payload=payload)

    _set_auth_cookies(
        response=response,
        tokens=result.tokens,
        config=config,
    )

    return result.user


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
        raise SessionNotFoundError()

    host = request.client.host if request.client else "Unknown"
    ip = request.headers.get("x-forwarded-for", host)

    user_agent = request.headers.get("user-agent", "Unknown")

    payload = RefreshOperationDTO(
        raw_refresh_token=raw_refresh_token,
        ip=ip,
        user_agent=user_agent,
    )

    result = await service.refresh(payload=payload)

    _set_auth_cookies(
        response=response,
        tokens=result.tokens,
        config=config,
    )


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
    raw_refresh_token = request.cookies.get(AuthCookies.REFRESH_TOKEN)

    if raw_refresh_token is None:
        raise SessionNotFoundError()

    payload = LogoutOperationDTO(
        raw_refresh_token=raw_refresh_token,
    )

    await service.logout(payload=payload)

    _clear_auth_cookies(response)
