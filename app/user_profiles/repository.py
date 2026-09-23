from typing import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.db.session import DBSessionDep
from app.core.repositories.base import AbstractRepository
from app.user_profiles.exceptions import map_integrity_error
from app.user_profiles.model import UserProfile
from app.user_profiles.schemas import UserProfileCreateDTO, UserProfileUpdateDTO


class UserProfileRepository(
    AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO]
):
    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get_many(self, *, limit: int, offset: int) -> Sequence[UserProfile]:
        stmt = (
            select(UserProfile)
            .limit(limit)
            .offset(offset)
            .order_by(UserProfile.user_id)
        )

        rows = await self._db.execute(stmt)

        return rows.scalars().all()

    async def get_one(self, *, id: UUID) -> UserProfile | None:
        return await self._db.get(UserProfile, id)

    async def create_one(self, *, payload: UserProfileCreateDTO) -> UUID:
        profile = UserProfile(**payload.model_dump())

        self._db.add(profile)

        try:
            await self._db.commit()
        except IntegrityError as err:
            await self._db.rollback()
            raise map_integrity_error(err) from err

        await self._db.refresh(profile)
        return profile.user_id

    async def update_one(
        self, *, id: UUID, payload: UserProfileUpdateDTO
    ) -> UUID | None:
        profile = await self._db.get(UserProfile, id)

        if profile is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(profile, k, v)

        try:
            await self._db.commit()
        except IntegrityError as err:
            await self._db.rollback()
            raise map_integrity_error(err) from err

        await self._db.refresh(profile)
        return profile.user_id

    async def delete_one(self, *, id: UUID) -> UUID | None:
        profile = await self._db.get(UserProfile, id)

        if profile is None:
            return None

        await self._db.delete(profile)
        await self._db.commit()

        return profile.user_id
