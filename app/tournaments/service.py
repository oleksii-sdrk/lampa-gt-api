from abc import abstractmethod
from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.tournaments.enums import TournamentStatus
from app.tournaments.model import Tournament
from app.tournaments.schemas import (
    TournamentCreateDTO,
    TournamentInsertDTO,
    TournamentPublicDTO,
    TournamentUpdateDTO,
)
from app.views.tournaments import TournamentDetailViewDTO, TournamentViewDTO


class TournamentRepositoryABC(
    AbstractRepository[Tournament, TournamentInsertDTO, TournamentUpdateDTO]
):
    @abstractmethod
    async def get_one_with_stages(self, *, id: UUID) -> Tournament | None: ...


class TournamentService:
    def __init__(self, repo: TournamentRepositoryABC):
        self._repo = repo

    async def get_many(
        self,
        *,
        limit: int,
        offset: int,
        status: TournamentStatus | None = None,
    ) -> list[TournamentDetailViewDTO]:
        filters = [] if status is None else [Tournament.status == status]
        rows = await self._repo.get_many(
            limit=limit,
            offset=offset,
            filters=filters,
        )

        return [TournamentDetailViewDTO.model_validate(row) for row in rows]

    async def get_one(
        self,
        *,
        id: UUID,
    ) -> TournamentPublicDTO | None:
        row = await self._repo.get_one(id=id)

        return TournamentPublicDTO.model_validate(row) if row else None

    async def get_one_with_stages(
        self,
        *,
        id: UUID,
    ) -> TournamentDetailViewDTO | None:
        row = await self._repo.get_one_with_stages(id=id)

        return TournamentDetailViewDTO.model_validate(row) if row else None

    async def create_one(
        self,
        *,
        payload: TournamentCreateDTO,
        organizer_id: UUID,
    ) -> TournamentViewDTO:
        row = await self._repo.create_one(
            payload=TournamentInsertDTO(
                **payload.model_dump(),
                organizer_id=organizer_id,
            )
        )

        return TournamentViewDTO.model_validate(row)

    async def update_one(
        self,
        *,
        id: UUID,
        payload: TournamentUpdateDTO,
    ) -> TournamentViewDTO | None:
        row = await self._repo.update_one(id=id, payload=payload)

        return TournamentViewDTO.model_validate(row) if row else None

    async def delete_one(
        self,
        *,
        id: UUID,
    ) -> TournamentViewDTO | None:
        row = await self._repo.delete_one(id=id)

        return TournamentViewDTO.model_validate(row) if row else None
