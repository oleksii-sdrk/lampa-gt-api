from typing import Annotated

from fastapi import Depends

from app.tournament_stages.repository import TournamentStageRepository
from app.tournament_stages.service import (
    TournamentStageRepositoryABC,
    TournamentStageService,
)


def make_tournament_stage_repository(
    repo: Annotated[TournamentStageRepository, Depends()],
) -> TournamentStageRepositoryABC:
    return repo


type TournamentStageRepositoryDep = Annotated[
    TournamentStageRepositoryABC,
    Depends(make_tournament_stage_repository),
]


def make_tournament_stage_service(
    repo: TournamentStageRepositoryDep,
) -> TournamentStageService:
    return TournamentStageService(repo)


type TournamentStageServiceDep = Annotated[
    TournamentStageService,
    Depends(make_tournament_stage_service),
]
