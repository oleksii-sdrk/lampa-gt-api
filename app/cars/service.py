from uuid import UUID

from app.cars.model import Car
from app.cars.schemas import CarCreateDTO, CarReadDTO, CarUpdateDTO
from app.core.repositories.base import AbstractRepository
from app.views.cars import CarViewDTO

type CarRepositoryABC = AbstractRepository[Car, CarCreateDTO, CarUpdateDTO]


class CarService:
    def __init__(self, repo: CarRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int,
        offset: int,
    ) -> list[CarViewDTO]:
        rows = await self._repo.get_many(
            limit=limit,
            offset=offset,
        )

        return [CarViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> CarViewDTO | None:
        row = await self._repo.get_one(id=id)

        return CarViewDTO.model_validate(row) if row else None

    async def create_one(
        self,
        *,
        payload: CarCreateDTO,
    ) -> CarReadDTO:
        row = await self._repo.create_one(payload=payload)
        return CarReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: CarUpdateDTO,
    ) -> CarReadDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return CarReadDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> CarReadDTO | None:
        row = await self._repo.delete_one(id=id)

        return CarReadDTO.model_validate(row) if row else None
