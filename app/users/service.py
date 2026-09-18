from uuid import UUID

from app.users.repository import AbstractUserRepository
from app.users.schemas import (
    UserCreateDTO,
    UserReadDTO,
    UserReadWithCredentialsDTO,
    UserUpdateDTO,
)


class UserService:
    def __init__(self, repo: AbstractUserRepository):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[UserReadDTO]:
        rows = await self._repo.get_many(limit=limit, offset=offset)
        return [UserReadDTO.model_validate(room) for room in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> UserReadDTO | None:
        row = await self._repo.get_one(id=id)

        if row is None:
            return None

        return UserReadDTO.model_validate(row)

    async def get_one_with_credentials(
        self,
        *,
        email: str,
    ) -> UserReadWithCredentialsDTO | None:
        row = await self._repo.get_by_email(email=email)

        if row is None:
            return None

        return UserReadWithCredentialsDTO.model_validate(row)

    async def create_one(
        self,
        *,
        payload: UserCreateDTO,
    ) -> UUID:
        return await self._repo.create_one(payload=payload)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: UserUpdateDTO,
    ) -> UUID | None:
        return await self._repo.update_one(id=id, payload=payload)

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> UUID | None:
        return await self._repo.delete_one(id=id)
