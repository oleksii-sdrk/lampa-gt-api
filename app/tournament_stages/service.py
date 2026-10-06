from uuid import UUID

from app.core.repositories.base import AbstractBulkRepository
from app.tournament_stages.exceptions import TournamentStageNotFoundError
from app.tournament_stages.model import TournamentStage
from app.tournament_stages.schemas import (
    TournamentStageInsertDTO,
    TournamentStagesBulkCreateDTO,
    TournamentStagesBulkUpdateDTO,
    TournamentStageUpdateDTO,
)
from app.views.tournament_stages import TournamentStageViewDTO


class TournamentStageRepositoryABC(
    AbstractBulkRepository[
        TournamentStage, TournamentStageInsertDTO, TournamentStageUpdateDTO
    ]
):
    pass


class TournamentStageService:
    def __init__(self, repo: TournamentStageRepositoryABC):
        self._repo = repo

    async def create_many(
        self,
        *,
        tournament_id: UUID,
        payload: TournamentStagesBulkCreateDTO,
    ) -> list[TournamentStageViewDTO]:
        rows = await self._repo.create_many(
            payloads=[
                TournamentStageInsertDTO(
                    **item.model_dump(),
                    tournament_id=tournament_id,
                )
                for item in payload.items
            ]
        )

        return [TournamentStageViewDTO.model_validate(row) for row in rows]

    async def update_many(
        self,
        *,
        tournament_id: UUID,
        payload: TournamentStagesBulkUpdateDTO,
    ) -> list[TournamentStageViewDTO]:
        ids = [item.id for item in payload.items]
        found = await self._repo.get_many(
            filters=[
                TournamentStage.id.in_(ids),
                TournamentStage.tournament_id == tournament_id,
            ]
        )

        if len(found) != len(ids):
            raise TournamentStageNotFoundError()

        rows = await self._repo.update_many(
            payloads={
                item.id: TournamentStageUpdateDTO.model_validate(
                    item.model_dump(exclude={"id"}, exclude_unset=True)
                )
                for item in payload.items
            }
        )

        return [TournamentStageViewDTO.model_validate(row) for row in rows]

    async def delete_many(
        self,
        *,
        ids: list[UUID],
        tournament_id: UUID,
    ) -> list[TournamentStageViewDTO]:
        found = await self._repo.get_many(
            filters=[
                TournamentStage.id.in_(ids),
                TournamentStage.tournament_id == tournament_id,
            ]
        )

        if len(found) != len(ids):
            raise TournamentStageNotFoundError()

        rows = await self._repo.delete_many(ids=ids)

        return [TournamentStageViewDTO.model_validate(r) for r in rows]
