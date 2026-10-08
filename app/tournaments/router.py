from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.auth.dependencies import CurrentUserIdDep, verify_profile_complete
from app.core.schemas.base import PaginationQuery
from app.tournament_participants.dependencies import ParticipantServiceDep
from app.tournament_participants.schemas import (
    TournamentParticipationPublicDTO,
    TournamentStageParticipationPublicDTO,
)
from app.tournaments.dependencies import TournamentServiceDep, verify_organizer
from app.tournaments.enums import TournamentStatus
from app.tournaments.schemas import (
    TournamentCreateDTO,
    TournamentUpdateDTO,
)
from app.views.tournaments import TournamentDetailViewDTO, TournamentViewDTO

tournament_router = APIRouter(
    prefix="/tournaments",
    tags=["Tournaments"],
)


class GetTournamentsQuery(PaginationQuery):
    status: TournamentStatus | None = None


@tournament_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_tournaments(
    q: Annotated[GetTournamentsQuery, Query()],
    service: TournamentServiceDep,
) -> list[TournamentDetailViewDTO]:
    return await service.get_many(
        limit=q.limit, offset=q.offset, status=q.status
    )


@tournament_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_profile_complete)],
)
async def create_tournament(
    payload: Annotated[TournamentCreateDTO, Body()],
    current_user_id: CurrentUserIdDep,
    service: TournamentServiceDep,
) -> TournamentViewDTO:
    return await service.create_one(
        payload=payload, organizer_id=current_user_id
    )


@tournament_router.get(
    "/{tournament_id}",
    status_code=status.HTTP_200_OK,
)
async def get_tournament(
    tournament_id: Annotated[UUID, Path()],
    service: TournamentServiceDep,
) -> TournamentDetailViewDTO:
    return await service.get_one_detailed(id=tournament_id)


@tournament_router.patch(
    "/{tournament_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def update_tournament(
    tournament_id: Annotated[UUID, Path()],
    payload: Annotated[TournamentUpdateDTO, Body()],
    service: TournamentServiceDep,
) -> TournamentViewDTO:
    return await service.update_one(id=tournament_id, payload=payload)


@tournament_router.delete(
    "/{tournament_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_organizer)],
)
async def delete_tournament(
    tournament_id: Annotated[UUID, Path()],
    service: TournamentServiceDep,
) -> TournamentViewDTO:
    return await service.delete_one(id=tournament_id)


@tournament_router.post(
    "/{tournament_id}/participants/current",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_profile_complete)],
)
async def add_tournament_participant(
    tournament_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: ParticipantServiceDep,
) -> TournamentParticipationPublicDTO:
    return await service.add_tournament_participant(
        tournament_id=tournament_id, user_id=current_user_id
    )


@tournament_router.delete(
    "/{tournament_id}/participants/current",
    status_code=status.HTTP_200_OK,
)
async def remove_tournament_participant(
    tournament_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: ParticipantServiceDep,
) -> TournamentParticipationPublicDTO:
    return await service.remove_tournament_participant(
        tournament_id=tournament_id, user_id=current_user_id
    )


@tournament_router.post(
    "/{tournament_id}/stages/{stage_id}/participants/current",
    status_code=status.HTTP_201_CREATED,
)
async def add_stage_participant(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: ParticipantServiceDep,
) -> TournamentStageParticipationPublicDTO:
    return await service.add_stage_participant(
        tournament_id=tournament_id, stage_id=stage_id, user_id=current_user_id
    )


@tournament_router.delete(
    "/{tournament_id}/stages/{stage_id}/participants/current",
    status_code=status.HTTP_200_OK,
)
async def remove_stage_participant(
    tournament_id: Annotated[UUID, Path()],
    stage_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: ParticipantServiceDep,
) -> TournamentStageParticipationPublicDTO:
    return await service.remove_stage_participant(
        tournament_id=tournament_id, stage_id=stage_id, user_id=current_user_id
    )
