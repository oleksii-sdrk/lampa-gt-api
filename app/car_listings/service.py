from uuid import UUID

from app.car_listings.exceptions import CarListingNotFoundError
from app.car_listings.model import CarListing
from app.car_listings.schemas import (
    CarListingCreateDTO,
    CarListingReadDTO,
    CarListingUpdateDTO,
)
from app.core.repositories.base import AbstractRepository
from app.views.car_listings import CarListingViewDTO

type CarListingRepositoryABC = AbstractRepository[
    CarListing, CarListingCreateDTO, CarListingUpdateDTO
]


class CarListingService:
    def __init__(self, repo: CarListingRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int | None = 100,
        offset: int = 0,
    ) -> list[CarListingViewDTO]:
        rows = await self._repo.get_many(
            limit=limit,
            offset=offset,
        )

        return [CarListingViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> CarListingViewDTO:
        row = await self._repo.get_one(id=id)

        if row is None:
            raise CarListingNotFoundError()

        return CarListingViewDTO.model_validate(row)

    async def create_one(
        self,
        *,
        payload: CarListingCreateDTO,
    ) -> CarListingReadDTO:
        row = await self._repo.create_one(payload=payload)

        return CarListingReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: CarListingUpdateDTO,
    ) -> CarListingReadDTO:
        row = await self._repo.update_one(id=id, payload=payload)

        if row is None:
            raise CarListingNotFoundError()

        return CarListingReadDTO.model_validate(row)

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> CarListingReadDTO:
        row = await self._repo.delete_one(id=id)

        if row is None:
            raise CarListingNotFoundError()

        return CarListingReadDTO.model_validate(row)
