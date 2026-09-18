from uuid import UUID

from supabase import AsyncClient, AuthApiError

from app.auth.exceptions import InvalidCredentialsError, InvalidRefreshTokenError
from app.auth.schemas import (
    AuthResult,
    AuthTokenPair,
    LogoutOperationDTO,
    RefreshOperationDTO,
    SignInPayloadDTO,
    SignUpPayloadDTO,
)


class AuthService:
    """Proxies auth operations to Supabase Auth (GoTrue).

    Identity (email, password, sessions) lives entirely in Supabase now —
    this service no longer touches the database directly. Profile data
    (app.users) is a separate concern, composed at the router level.
    """

    def __init__(self, supabase: AsyncClient):
        self._supabase = supabase

    async def signup(self, *, payload: SignUpPayloadDTO) -> UUID:
        try:
            response = await self._supabase.auth.sign_up(
                {"email": payload.email, "password": payload.password}
            )
        except AuthApiError as err:
            raise InvalidCredentialsError() from err

        if response.user is None:
            raise InvalidCredentialsError()

        return UUID(response.user.id)

    async def signin(self, *, payload: SignInPayloadDTO) -> AuthResult:
        try:
            response = await self._supabase.auth.sign_in_with_password(
                {"email": payload.email, "password": payload.password}
            )
        except AuthApiError as err:
            raise InvalidCredentialsError() from err

        if response.session is None or response.user is None:
            raise InvalidCredentialsError()

        return AuthResult(
            user_id=UUID(response.user.id),
            tokens=AuthTokenPair(
                access_token=response.session.access_token,
                refresh_token=response.session.refresh_token,
            ),
        )

    async def refresh(self, *, payload: RefreshOperationDTO) -> AuthResult:
        try:
            response = await self._supabase.auth.refresh_session(
                payload.refresh_token
            )
        except AuthApiError as err:
            raise InvalidRefreshTokenError() from err

        if response.session is None or response.user is None:
            raise InvalidRefreshTokenError()

        return AuthResult(
            user_id=UUID(response.user.id),
            tokens=AuthTokenPair(
                access_token=response.session.access_token,
                refresh_token=response.session.refresh_token,
            ),
        )

    async def logout(self, *, payload: LogoutOperationDTO) -> None:
        # Hydrate this request's client with the caller's session so
        # sign_out can revoke it server-side (a client with no session
        # loaded has nothing to revoke).
        await self._supabase.auth.set_session(
            payload.access_token, payload.refresh_token
        )
        await self._supabase.auth.sign_out()
