from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid7

import jwt
from fastapi.concurrency import run_in_threadpool

from app.auth.exceptions import (
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from app.auth.schemas import (
    LogoutOperationDTO,
    RefreshOperationDTO,
    RefreshResult,
    SignInOperationDTO,
    SignInResult,
    SignUpOperationDTO,
)
from app.core.config import Settings
from app.security.password import DUMMY_HASH, hash_password, verify_password
from app.security.tokens import (
    AuthTokenEnum,
    AuthTokenPair,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.session.exceptions import (
    SessionExpiredError,
    SessionNotFoundError,
    SessionReuseDetectedError,
)
from app.session.service import SessionService
from app.users.schemas import UserCreateDTO, UserReadDTO
from app.users.service import UserService


class AuthService:
    def __init__(
        self,
        user_service: UserService,
        session_service: SessionService,
        settings: Settings,
    ):
        self._user_service = user_service
        self._session_service = session_service
        self._settings = settings

    def _issue_tokens(
        self,
        *,
        user_id: UUID,
        jti: UUID,
        issued_at: datetime,
    ) -> tuple[str, str, datetime]:
        access_expires_at = issued_at + timedelta(
            seconds=self._settings.access_token_ttl_seconds
        )
        refresh_expires_at = issued_at + timedelta(
            seconds=self._settings.refresh_token_ttl_seconds
        )

        access_token = create_access_token(
            user_id=user_id,
            issued_at=issued_at,
            expires_at=access_expires_at,
        )
        refresh_token = create_refresh_token(
            user_id=user_id,
            jti=jti,
            issued_at=issued_at,
            expires_at=refresh_expires_at,
        )

        return access_token, refresh_token, refresh_expires_at

    async def signup(self, *, payload: SignUpOperationDTO) -> UUID:
        password_hash = await run_in_threadpool(hash_password, payload.password)
        create_dto = UserCreateDTO(
            **payload.model_dump(exclude={"password"}),
            password_hash=password_hash,
        )
        return await self._user_service.create_one(payload=create_dto)

    async def signin(
        self,
        *,
        payload: SignInOperationDTO,
    ) -> SignInResult:
        user = await self._user_service.get_one_with_credentials(email=payload.email)

        is_password_valid = await run_in_threadpool(
            verify_password,
            payload.password,
            user.password_hash if user else DUMMY_HASH,
        )

        if user is None or not is_password_valid or not user.is_active:
            raise InvalidCredentialsError()

        jti = uuid7()
        now = datetime.now(UTC)
        access_token, refresh_token, refresh_expires_at = self._issue_tokens(
            user_id=user.id,
            jti=jti,
            issued_at=now,
        )

        await self._session_service.create(
            jti=jti,
            user_id=user.id,
            refresh_token=refresh_token,
            expires_at=refresh_expires_at,
            user_agent=payload.user_agent,
            ip=payload.ip,
        )

        tokens = AuthTokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
        )

        return SignInResult(
            user=UserReadDTO.model_validate(user),
            tokens=tokens,
        )

    async def refresh(
        self,
        *,
        payload: RefreshOperationDTO,
    ) -> RefreshResult:
        try:
            decoded = decode_token(
                payload.raw_refresh_token,
                expected_type=AuthTokenEnum.REFRESH,
            )
        except jwt.InvalidTokenError:
            raise InvalidRefreshTokenError()

        try:
            session = await self._session_service.validate(
                jti=UUID(decoded["jti"]),
                raw_token=payload.raw_refresh_token,
            )
        except (
            SessionNotFoundError,
            SessionExpiredError,
            SessionReuseDetectedError,
        ):
            raise InvalidRefreshTokenError()

        user = await self._user_service.get_one(id=session.user_id)

        if user is None or not user.is_active:
            raise InvalidRefreshTokenError()

        new_jti = uuid7()
        now = datetime.now(UTC)
        access_token, refresh_token, refresh_expires_at = self._issue_tokens(
            jti=new_jti,
            user_id=user.id,
            issued_at=now,
        )

        await self._session_service.rotate(old_jti=session.id, new_jti=new_jti)
        await self._session_service.create(
            jti=new_jti,
            user_id=user.id,
            refresh_token=refresh_token,
            expires_at=refresh_expires_at,
            user_agent=payload.user_agent,
            ip=payload.ip,
        )

        tokens = AuthTokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
        )

        return RefreshResult(
            user=user,
            tokens=tokens,
        )

    async def logout(self, *, payload: LogoutOperationDTO) -> None:
        decoded = decode_token(
            payload.raw_refresh_token,
            expected_type=AuthTokenEnum.REFRESH,
        )

        await self._session_service.revoke(jti=UUID(decoded["jti"]))
