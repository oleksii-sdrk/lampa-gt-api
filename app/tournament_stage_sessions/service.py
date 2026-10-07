from abc import abstractmethod
from uuid import UUID

from app.core.repositories.base import AbstractBulkRepository
from app.tournament_stage_sessions.exceptions import (
    TournamentStageSessionNotFoundError,
)
from app.tournament_stage_sessions.model import TournamentStageSession
from app.tournament_stage_sessions.schemas import (
    TournamentStageSessionInsertDTO,
    TournamentStageSessionReadDTO,
    TournamentStageSessionsBulkCreateDTO,
    TournamentStageSessionsBulkUpdateDTO,
    TournamentStageSessionUpdateDTO,
)
from app.tournament_stages.exceptions import TournamentStageNotFoundError
from app.tournament_stages.model import TournamentStage


class TournamentStageSessionRepositoryABC(
    AbstractBulkRepository[
        TournamentStageSession,
        TournamentStageSessionInsertDTO,
        TournamentStageSessionUpdateDTO,
    ]
):
    @abstractmethod
    async def stage_exists(
        self, *, stage_id: UUID, tournament_id: UUID
    ) -> bool: ...


class TournamentStageSessionService:
    """Every method is scoped by `tournament_id` and `stage_id` from the path.

    A stage that is not in the tournament is a 404, so a session can only be
    reached through the tournament it belongs to.
    """

    def __init__(self, repo: TournamentStageSessionRepositoryABC):
        self._repo = repo

    async def create_many(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        payload: TournamentStageSessionsBulkCreateDTO,
    ) -> list[TournamentStageSessionReadDTO]:
        is_stage_existing = await self._repo.stage_exists(
            stage_id=stage_id,
            tournament_id=tournament_id,
        )

        if not is_stage_existing:
            raise TournamentStageNotFoundError()

        rows = await self._repo.create_many(
            payloads=[
                TournamentStageSessionInsertDTO(
                    **item.model_dump(), stage_id=stage_id
                )
                for item in payload.items
            ]
        )

        return [
            TournamentStageSessionReadDTO.model_validate(row) for row in rows
        ]

    async def update_many(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        payload: TournamentStageSessionsBulkUpdateDTO,
    ) -> list[TournamentStageSessionReadDTO]:
        rows = await self._repo.update_many(
            payloads={
                item.id: TournamentStageSessionUpdateDTO.model_validate(
                    item.model_dump(exclude={"id"}, exclude_unset=True)
                )
                for item in payload.items
            },
            filters=[
                TournamentStageSession.stage_id == stage_id,
                TournamentStageSession.stage.has(
                    TournamentStage.tournament_id == tournament_id
                ),
            ],
        )

        if len(rows) != len(payload.items):
            raise TournamentStageSessionNotFoundError()

        return [
            TournamentStageSessionReadDTO.model_validate(row) for row in rows
        ]

    async def delete_many(
        self, *, tournament_id: UUID, stage_id: UUID, ids: list[UUID]
    ) -> list[TournamentStageSessionReadDTO]:
        rows = await self._repo.delete_many(
            ids=ids,
            filters=[
                TournamentStageSession.stage_id == stage_id,
                TournamentStageSession.stage.has(
                    TournamentStage.tournament_id == tournament_id
                ),
            ],
        )

        if len(rows) != len(ids):
            raise TournamentStageSessionNotFoundError()

        return [
            TournamentStageSessionReadDTO.model_validate(row) for row in rows
        ]
