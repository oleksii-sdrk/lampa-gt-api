from typing import Annotated

from fastapi import Depends

from app.tournament_stage_sessions.repository import (
    TournamentStageSessionRepository,
)
from app.tournament_stage_sessions.service import (
    TournamentStageSessionRepositoryABC,
    TournamentStageSessionService,
)


def make_tournament_stage_session_repository(
    repo: Annotated[TournamentStageSessionRepository, Depends()],
) -> TournamentStageSessionRepositoryABC:
    return repo


type TournamentStageSessionRepositoryDep = Annotated[
    TournamentStageSessionRepositoryABC,
    Depends(make_tournament_stage_session_repository),
]


def make_tournament_stage_session_service(
    repo: TournamentStageSessionRepositoryDep,
) -> TournamentStageSessionService:
    return TournamentStageSessionService(repo)


type TournamentStageSessionServiceDep = Annotated[
    TournamentStageSessionService,
    Depends(make_tournament_stage_session_service),
]
