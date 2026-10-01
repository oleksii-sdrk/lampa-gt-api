from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.track_layouts.model import TrackLayout
from app.track_layouts.schemas import (
    TrackLayoutCreateDTO,
    TrackLayoutReadDTO,
    TrackLayoutUpdateDTO,
)
from app.views.track_layouts import TrackLayoutViewDTO

type TrackLayoutRepositoryABC = AbstractRepository[
    TrackLayout,
    TrackLayoutCreateDTO,
    TrackLayoutUpdateDTO,
]


class TrackLayoutService:
    def __init__(self, repo: TrackLayoutRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int,
        offset: int,
    ) -> list[TrackLayoutViewDTO]:
        rows = await self._repo.get_many(limit=limit, offset=offset)
        return [TrackLayoutViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> TrackLayoutViewDTO | None:
        row = await self._repo.get_one(id=id)

        if row is None:
            return None

        return TrackLayoutViewDTO.model_validate(row)

    async def create_one(
        self,
        *,
        payload: TrackLayoutCreateDTO,
    ) -> TrackLayoutReadDTO:
        row = await self._repo.create_one(payload=payload)

        return TrackLayoutReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: TrackLayoutUpdateDTO,
    ) -> TrackLayoutReadDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return TrackLayoutReadDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> TrackLayoutReadDTO | None:
        row = await self._repo.delete_one(id=id)

        return TrackLayoutReadDTO.model_validate(row) if row else None
