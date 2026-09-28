from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.user_profiles.model import UserProfile
from app.user_profiles.schemas import (
    UserProfileCreateDTO,
    UserProfileReadDTO,
    UserProfileUpdateDTO,
)

type UserProfileRepositoryABC = AbstractRepository[
    UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO
]


class UserProfileService:
    def __init__(self, repo: UserProfileRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[UserProfileReadDTO]:
        rows = await self._repo.get_many(limit=limit, offset=offset)
        return [UserProfileReadDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> UserProfileReadDTO | None:
        row = await self._repo.get_one(id=id)

        if row is None:
            return None

        return UserProfileReadDTO.model_validate(row)

    async def create_one(
        self,
        *,
        payload: UserProfileCreateDTO,
    ) -> UserProfileReadDTO:
        row = await self._repo.create_one(payload=payload)

        return UserProfileReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: UserProfileUpdateDTO,
    ) -> UserProfileReadDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return UserProfileReadDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> UserProfileReadDTO | None:
        row = await self._repo.delete_one(id=id)

        return UserProfileReadDTO.model_validate(row) if row else None
