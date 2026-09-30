from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select

from app.core.repositories.base import AbstractRepository
from app.user_profiles.model import UserProfile
from app.user_profiles.schemas import UserProfileCreateDTO, UserProfileUpdateDTO


class UserProfileRepository(
    AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO]
):
    entity_name = "User profile"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[UserProfile]:
        stmt = (
            select(UserProfile)
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(UserProfile.user_id)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.user_id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def create_one(self, *, payload: UserProfileCreateDTO) -> UserProfile:
        row = UserProfile(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        return row

    async def update_one(
        self, *, id: UUID, payload: UserProfileUpdateDTO
    ) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.user_id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        await self._db.refresh(row)
        return row

    async def delete_one(self, *, id: UUID) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.user_id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row
