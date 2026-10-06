from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.core.schemas.base import BaseDeleteDTO
from app.tournament_stages.dependencies import TournamentStageServiceDep
from app.tournament_stages.exceptions import TournamentStageNotFoundError
from app.tournament_stages.schemas import (
    TournamentStagesBulkCreateDTO,
    TournamentStagesBulkUpdateDTO,
)
from app.tournaments.dependencies import verify_organizer
from app.views.tournament_stages import TournamentStageViewDTO

tournament_stage_router = APIRouter(
    prefix="/tournaments/{tournament_id}/stages",
    tags=["Tournament stages"],
)


@tournament_stage_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_create_tournament_stages(
    tournament_id: Annotated[UUID, Path()],
    payload: Annotated[TournamentStagesBulkCreateDTO, Body()],
    service: TournamentStageServiceDep,
) -> list[TournamentStageViewDTO]:
    return await service.create_many(tournament_id=tournament_id, payload=payload)


@tournament_stage_router.patch(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_update_tournament_stages(
    tournament_id: Annotated[UUID, Path()],
    payload: Annotated[TournamentStagesBulkUpdateDTO, Body()],
    service: TournamentStageServiceDep,
) -> list[TournamentStageViewDTO]:
    return await service.update_many(tournament_id=tournament_id, payload=payload)


@tournament_stage_router.delete(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_delete_tournament_stages(
    tournament_id: Annotated[UUID, Path()],
    q: Annotated[BaseDeleteDTO, Query()],
    service: TournamentStageServiceDep,
) -> list[TournamentStageViewDTO]:
    result = await service.delete_many(ids=q.ids, tournament_id=tournament_id)

    if not result:
        raise TournamentStageNotFoundError()

    return result
