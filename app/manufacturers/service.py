from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.manufacturers.model import Manufacturer
from app.manufacturers.schemas import (
    ManufacturerCreateDTO,
    ManufacturerReadDTO,
    ManufacturerUpdateDTO,
)
from app.views.manufacturers import ManufacturerViewDTO

type ManufacturerRepositoryABC = AbstractRepository[
    Manufacturer, ManufacturerCreateDTO, ManufacturerUpdateDTO
]


class ManufacturerService:
    def __init__(self, repo: ManufacturerRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int,
        offset: int,
    ) -> list[ManufacturerViewDTO]:
        rows = await self._repo.get_many(
            limit=limit,
            offset=offset,
        )

        return [ManufacturerViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> ManufacturerViewDTO | None:
        row = await self._repo.get_one(id=id)

        return ManufacturerViewDTO.model_validate(row) if row else None

    async def create_one(
        self,
        *,
        payload: ManufacturerCreateDTO,
    ) -> ManufacturerReadDTO:
        row = await self._repo.create_one(payload=payload)

        return ManufacturerReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: ManufacturerUpdateDTO,
    ) -> ManufacturerReadDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return ManufacturerReadDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> ManufacturerReadDTO | None:
        row = await self._repo.delete_one(id=id)

        return ManufacturerReadDTO.model_validate(row) if row else None
