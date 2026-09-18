import hashlib
import secrets
from datetime import UTC, datetime
from uuid import UUID

from app.session.exceptions import (
    SessionExpiredError,
    SessionNotFoundError,
    SessionReuseDetectedError,
)
from app.session.model import AuthSession
from app.session.repository import AbstractSessionRepository
from app.session.schemas import (
    AuthSessionCreateDTO,
    AuthSessionReadDTO,
    AuthSessionUpdateDTO,
)


class SessionService:
    def __init__(self, repo: AbstractSessionRepository):
        self._repo = repo

    def _hash_token(self, raw_token: str) -> str:
        return hashlib.sha256(raw_token.encode()).hexdigest()

    async def create(
        self,
        *,
        jti: UUID,
        user_id: UUID,
        refresh_token: str,
        expires_at: datetime,
        user_agent: str,
        ip: str,
    ) -> UUID:
        payload = AuthSessionCreateDTO(
            id=jti,
            user_id=user_id,
            token_hash=self._hash_token(refresh_token),
            expires_at=expires_at,
            user_agent=user_agent,
            ip=ip,
        )
        return await self._repo.create_one(payload=payload)

    async def validate(self, *, jti: UUID, raw_token: str) -> AuthSessionReadDTO:
        session = await self._repo.get_one(id=jti)

        if session is None:
            raise SessionNotFoundError()

        if session.revoked_at is not None:
            await self._repo.revoke_all_for_user(user_id=session.user_id)
            raise SessionReuseDetectedError(user_id=session.user_id)

        if session.expires_at < datetime.now(UTC):
            raise SessionExpiredError()

        if not secrets.compare_digest(session.token_hash, self._hash_token(raw_token)):
            raise SessionNotFoundError()

        return AuthSessionReadDTO.model_validate(session)

    async def rotate(self, *, old_jti: UUID, new_jti: UUID) -> None:
        await self._repo.update_one(
            id=old_jti,
            payload=AuthSessionUpdateDTO(
                revoked_at=datetime.now(UTC),
                replaced_by=new_jti,
            ),
        )

    async def revoke(self, *, jti: UUID) -> None:
        await self._repo.update_one(
            id=jti, payload=AuthSessionUpdateDTO(revoked_at=datetime.now(UTC))
        )

    async def revoke_all(self, *, user_id: UUID) -> None:
        await self._repo.revoke_all_for_user(user_id=user_id)
