from abc import abstractmethod
from uuid import UUID

from app.core.repositories.base import AbstractBulkRepository
from app.stage_sessions.exceptions import StageSessionNotFoundError
from app.stage_sessions.model import StageSession
from app.stage_sessions.schemas import (
    StageSessionInsertDTO,
    StageSessionReadDTO,
    StageSessionsBulkCreateDTO,
    StageSessionsBulkUpdateDTO,
    StageSessionUpdateDTO,
)
from app.tournament_stages.exceptions import TournamentStageNotFoundError
from app.tournament_stages.model import TournamentStage


class StageSessionRepositoryABC(
    AbstractBulkRepository[StageSession, StageSessionInsertDTO, StageSessionUpdateDTO]
):
    @abstractmethod
    async def stage_exists(self, *, stage_id: UUID, tournament_id: UUID) -> bool: ...


class StageSessionService:
    """Every method is scoped by `tournament_id` and `stage_id` from the path.

    A stage that is not in the tournament is a 404, so a session can only be
    reached through the tournament it belongs to.
    """

    def __init__(
        self,
        repo: StageSessionRepositoryABC,
    ):
        self._repo = repo

    async def create_many(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        payload: StageSessionsBulkCreateDTO,
    ) -> list[StageSessionReadDTO]:
        is_stage_existing = await self._repo.stage_exists(
            stage_id=stage_id,
            tournament_id=tournament_id,
        )

        if not is_stage_existing:
            raise TournamentStageNotFoundError()

        rows = await self._repo.create_many(
            payloads=[
                StageSessionInsertDTO(**item.model_dump(), stage_id=stage_id)
                for item in payload.items
            ]
        )

        return [StageSessionReadDTO.model_validate(row) for row in rows]

    async def update_many(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        payload: StageSessionsBulkUpdateDTO,
    ) -> list[StageSessionReadDTO]:
        ids = [item.id for item in payload.items]
        found = await self._repo.get_many(
            filters=[
                StageSession.id.in_(ids),
                StageSession.stage_id == stage_id,
                StageSession.stage.has(TournamentStage.tournament_id == tournament_id),
            ]
        )

        if len(found) != len(ids):
            raise StageSessionNotFoundError()

        rows = await self._repo.update_many(
            payloads={
                item.id: StageSessionUpdateDTO.model_validate(
                    item.model_dump(exclude={"id"}, exclude_unset=True)
                )
                for item in payload.items
            }
        )

        return [StageSessionReadDTO.model_validate(row) for row in rows]

    async def delete_many(
        self,
        *,
        tournament_id: UUID,
        stage_id: UUID,
        ids: list[UUID],
    ) -> list[StageSessionReadDTO]:
        found = await self._repo.get_many(
            filters=[
                StageSession.id.in_(ids),
                StageSession.stage_id == stage_id,
                StageSession.stage.has(TournamentStage.tournament_id == tournament_id),
            ]
        )

        if len(found) != len(ids):
            raise StageSessionNotFoundError()

        rows = await self._repo.delete_many(ids=ids)

        return [StageSessionReadDTO.model_validate(r) for r in rows]
