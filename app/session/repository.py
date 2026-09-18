from abc import abstractmethod
from datetime import UTC, datetime
from typing import Sequence
from uuid import UUID

from sqlalchemy import select, update

from app.core.db.session import DBSessionDep
from app.core.repositories.base import AbstractRepository
from app.session.model import AuthSession
from app.session.schemas import AuthSessionCreateDTO, AuthSessionUpdateDTO


class AbstractSessionRepository(
    AbstractRepository[AuthSession, AuthSessionCreateDTO, AuthSessionUpdateDTO]
):
    @abstractmethod
    async def revoke_all_for_user(self, *, user_id: UUID) -> None: ...


class SessionRepository(AbstractSessionRepository):
    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get_many(self, *, limit: int, offset: int) -> Sequence[AuthSession]:
        stmt = select(AuthSession).limit(limit).offset(offset).order_by(AuthSession.id)

        result = await self._db.execute(stmt)

        return result.scalars().all()

    async def get_one(self, *, id: UUID) -> AuthSession | None:
        return await self._db.get(AuthSession, id)

    async def create_one(self, *, payload: AuthSessionCreateDTO) -> UUID:
        session = AuthSession(**payload.model_dump())

        self._db.add(session)

        await self._db.commit()
        await self._db.refresh(session)

        return session.id

    async def update_one(
        self, *, id: UUID, payload: AuthSessionUpdateDTO
    ) -> UUID | None:
        session = await self._db.get(AuthSession, id)

        if session is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(session, k, v)

        await self._db.commit()
        await self._db.refresh(session)

        return session.id

    async def delete_one(self, *, id: UUID) -> UUID | None:
        session = await self._db.get(AuthSession, id)

        if session is None:
            return None

        await self._db.delete(session)
        await self._db.commit()

        return session.id

    async def revoke_all_for_user(self, *, user_id: UUID) -> None:
        stmt = (
            update(AuthSession)
            .where(AuthSession.user_id == user_id, AuthSession.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )

        await self._db.execute(stmt)
        await self._db.commit()
