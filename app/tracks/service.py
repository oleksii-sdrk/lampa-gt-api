from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.tracks.model import Track
from app.tracks.schemas import (
    TrackCreateDTO,
    TrackReadDTO,
    TrackUpdateDTO,
)
from app.views.tracks import TrackViewDTO

type TrackRepositoryABC = AbstractRepository[Track, TrackCreateDTO, TrackUpdateDTO]


class TrackService:
    def __init__(self, repo: TrackRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int,
        offset: int,
    ) -> list[TrackViewDTO]:
        rows = await self._repo.get_many(limit=limit, offset=offset)
        return [TrackViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> TrackViewDTO | None:
        row = await self._repo.get_one(id=id)

        if row is None:
            return None

        return TrackViewDTO.model_validate(row)

    async def create_one(
        self,
        *,
        payload: TrackCreateDTO,
    ) -> TrackReadDTO:
        row = await self._repo.create_one(payload=payload)

        return TrackReadDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: TrackUpdateDTO,
    ) -> TrackReadDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return TrackReadDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> TrackReadDTO | None:
        row = await self._repo.delete_one(id=id)

        return TrackReadDTO.model_validate(row) if row else None
