from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.core.schemas.base import BaseDeleteDTO
from app.stage_sessions.dependencies import StageSessionServiceDep
from app.stage_sessions.exceptions import StageSessionNotFoundError
from app.stage_sessions.schemas import (
    StageSessionReadDTO,
    StageSessionsBulkCreateDTO,
    StageSessionsBulkUpdateDTO,
)
from app.tournaments.dependencies import verify_organizer

stage_session_router = APIRouter(
    prefix="/tournaments/{tournament_id}/stages/{stage_id}/sessions",
    tags=["Stage sessions"],
)


@stage_session_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_create_stage_sessions(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    payload: Annotated[StageSessionsBulkCreateDTO, Body()],
    service: StageSessionServiceDep,
) -> list[StageSessionReadDTO]:
    return await service.create_many(
        tournament_id=tournament_id,
        stage_id=stage_id,
        payload=payload,
    )


@stage_session_router.patch(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_update_stage_sessions(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    payload: Annotated[StageSessionsBulkUpdateDTO, Body()],
    service: StageSessionServiceDep,
) -> list[StageSessionReadDTO]:
    return await service.update_many(
        tournament_id=tournament_id, stage_id=stage_id, payload=payload
    )


@stage_session_router.delete(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def bulk_delete_stage_session(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    q: Annotated[BaseDeleteDTO, Query()],
    service: StageSessionServiceDep,
) -> list[StageSessionReadDTO]:
    result = await service.delete_many(
        tournament_id=tournament_id,
        stage_id=stage_id,
        ids=q.ids,
    )

    if not result:
        raise StageSessionNotFoundError()

    return result
