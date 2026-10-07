from typing import Annotated

from fastapi import Depends

from app.tournament_participants.repository import (
    TournamentParticipantRepository,
    TournamentStageParticipantRepository,
)
from app.tournament_participants.service import (
    ParticipantService,
    TournamentParticipantRepositoryABC,
    TournamentStageParticipantRepositoryABC,
)
from app.tournaments.dependencies import TournamentRepositoryDep


def make_tournament_participant_repository(
    repo: Annotated[TournamentParticipantRepository, Depends()],
) -> TournamentParticipantRepositoryABC:
    return repo


type TournamentParticipantRepositoryDep = Annotated[
    TournamentParticipantRepositoryABC,
    Depends(make_tournament_participant_repository),
]


def make_tournament_stage_participant_repository(
    repo: Annotated[TournamentStageParticipantRepository, Depends()],
) -> TournamentStageParticipantRepositoryABC:
    return repo


type TournamentStageParticipantRepositoryDep = Annotated[
    TournamentStageParticipantRepositoryABC,
    Depends(make_tournament_stage_participant_repository),
]


def make_participant_service(
    tournament_repo: TournamentRepositoryDep,
    tournament_participant_repo: TournamentParticipantRepositoryDep,
    tournament_stage_participant_repo: TournamentStageParticipantRepositoryDep,
) -> ParticipantService:
    return ParticipantService(
        tournament_repo=tournament_repo,
        tournament_participant_repo=tournament_participant_repo,
        stage_participant_repo=tournament_stage_participant_repo,
    )


type ParticipantServiceDep = Annotated[
    ParticipantService,
    Depends(make_participant_service),
]
