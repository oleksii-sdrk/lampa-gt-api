from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.manufacturers.exceptions import ManufacturerNotFoundError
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
        limit: int | None,
        offset: int,
        include_archived: bool,
    ) -> list[ManufacturerViewDTO]:
        rows = await self._repo.get_many(
            limit=limit,
            offset=offset,
            filters=Manufacturer.archived_filter(
                include_archived=include_archived,
            ),
        )

        return [ManufacturerViewDTO.model_validate(row) for row in rows]

    async def get_one(self, *, id: UUID) -> ManufacturerViewDTO:
        row = await self._repo.get_one(id=id)

        if row is None:
            raise ManufacturerNotFoundError()

        return ManufacturerViewDTO.model_validate(row)

    async def create_one(
        self, *, payload: ManufacturerCreateDTO
    ) -> ManufacturerReadDTO:
        row = await self._repo.create_one(payload=payload)

        return ManufacturerReadDTO.model_validate(row)

    async def update_one(
        self, *, id: UUID, payload: ManufacturerUpdateDTO
    ) -> ManufacturerReadDTO:
        row = await self._repo.update_one(id=id, payload=payload)

        if row is None:
            raise ManufacturerNotFoundError()

        return ManufacturerReadDTO.model_validate(row)

    async def delete_one(self, *, id: UUID) -> ManufacturerReadDTO:
        row = await self._repo.delete_one(id=id)

        if row is None:
            raise ManufacturerNotFoundError()

        return ManufacturerReadDTO.model_validate(row)
