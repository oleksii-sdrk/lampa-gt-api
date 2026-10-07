from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.core.schemas.base import BaseDeleteDTO
from app.tournament_stage_sessions.dependencies import (
    TournamentStageSessionServiceDep,
)
from app.tournament_stage_sessions.schemas import (
    TournamentStageSessionReadDTO,
    TournamentStageSessionsBulkCreateDTO,
    TournamentStageSessionsBulkUpdateDTO,
)
from app.tournaments.dependencies import verify_organizer

tournament_stage_session_router = APIRouter(
    prefix="/tournaments/{tournament_id}/stages/{stage_id}/sessions",
    tags=["Tournament stage sessions"],
)


@tournament_stage_session_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_create_sessions(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    payload: Annotated[TournamentStageSessionsBulkCreateDTO, Body()],
    service: TournamentStageSessionServiceDep,
) -> list[TournamentStageSessionReadDTO]:
    return await service.create_many(
        tournament_id=tournament_id,
        stage_id=stage_id,
        payload=payload,
    )


@tournament_stage_session_router.patch(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_update_sessions(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    payload: Annotated[TournamentStageSessionsBulkUpdateDTO, Body()],
    service: TournamentStageSessionServiceDep,
) -> list[TournamentStageSessionReadDTO]:
    return await service.update_many(
        tournament_id=tournament_id, stage_id=stage_id, payload=payload
    )


@tournament_stage_session_router.delete(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_delete_sessions(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    q: Annotated[BaseDeleteDTO, Query()],
    service: TournamentStageSessionServiceDep,
) -> list[TournamentStageSessionReadDTO]:
    return await service.delete_many(
        tournament_id=tournament_id,
        stage_id=stage_id,
        ids=q.ids,
    )
