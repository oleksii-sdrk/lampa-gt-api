from abc import abstractmethod
from uuid import UUID

from app.core.repositories.base import AbstractRepository
from app.tournaments.enums import TournamentStatus
from app.tournaments.exceptions import (
    TournamentNotFoundError,
    TournamentNotPublishableError,
)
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
    async def get_one_detailed(self, *, id: UUID) -> Tournament | None: ...

    @abstractmethod
    async def get_one_with_stages(self, *, id: UUID) -> Tournament | None: ...

    @abstractmethod
    async def has_race(self, *, id: UUID) -> bool: ...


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

    async def get_one(self, *, id: UUID) -> TournamentPublicDTO:
        row = await self._repo.get_one(id=id)

        if row is None:
            raise TournamentNotFoundError()

        return TournamentPublicDTO.model_validate(row)

    async def get_one_detailed(self, *, id: UUID) -> TournamentDetailViewDTO:
        row = await self._repo.get_one_detailed(id=id)

        if row is None:
            raise TournamentNotFoundError()

        return TournamentDetailViewDTO.model_validate(row)

    async def create_one(
        self, *, payload: TournamentCreateDTO, organizer_id: UUID
    ) -> TournamentViewDTO:
        row = await self._repo.create_one(
            payload=TournamentInsertDTO(
                **payload.model_dump(),
                organizer_id=organizer_id,
            )
        )

        return TournamentViewDTO.model_validate(row)

    async def update_one(
        self, *, id: UUID, payload: TournamentUpdateDTO
    ) -> TournamentViewDTO:
        # A published tournament has something to race: a stage with at least
        # one session that is not a qualifier.
        if payload.status == TournamentStatus.PUBLISHED and not (
            await self._repo.has_race(id=id)
        ):
            raise TournamentNotPublishableError()

        row = await self._repo.update_one(id=id, payload=payload)

        if row is None:
            raise TournamentNotFoundError()

        return TournamentViewDTO.model_validate(row)

    async def delete_one(self, *, id: UUID) -> TournamentViewDTO:
        row = await self._repo.delete_one(id=id)

        if row is None:
            raise TournamentNotFoundError()

        return TournamentViewDTO.model_validate(row)
