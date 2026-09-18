from abc import abstractmethod
from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.db.session import DBSessionDep
from app.core.repositories.base import AbstractRepository
from app.users.exceptions import map_integrity_error
from app.users.model import User
from app.users.schemas import UserCreateDTO, UserUpdateDTO


class AbstractUserRepository(
    AbstractRepository[User, UserCreateDTO, UserUpdateDTO],
):
    @abstractmethod
    async def get_by_email(self, *, email: str) -> User | None: ...


class UserRepository(AbstractUserRepository):
    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get_many(self, *, limit: int, offset: int) -> Sequence[User]:
        stmt = select(User).limit(limit).offset(offset).order_by(User.id)

        users = await self._db.execute(stmt)

        return users.scalars().all()

    async def get_one(self, *, id: UUID) -> User | None:
        return await self._db.get(User, id)

    async def get_by_email(self, *, email: str) -> User | None:
        stmt = select(User).where(User.email == email)

        result = await self._db.execute(stmt)

        return result.scalar_one_or_none()

    async def create_one(self, *, payload: UserCreateDTO) -> UUID:
        user = User(**payload.model_dump())

        self._db.add(user)

        try:
            await self._db.commit()
        except IntegrityError as err:
            await self._db.rollback()
            raise map_integrity_error(err) from err

        await self._db.refresh(user)
        return user.id

    async def update_one(self, *, id: UUID, payload: UserUpdateDTO) -> UUID | None:
        user = await self._db.get(User, id)

        if user is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(user, k, v)
        try:
            await self._db.commit()
        except IntegrityError as err:
            await self._db.rollback()
            raise map_integrity_error(err) from err

        await self._db.refresh(user)
        return user.id

    async def delete_one(self, *, id: UUID) -> UUID | None:
        user = await self._db.get(User, id)

        if user is None:
            return None

        await self._db.delete(user)
        await self._db.commit()

        return user.id
