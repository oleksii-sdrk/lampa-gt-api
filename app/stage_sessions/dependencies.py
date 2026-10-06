from typing import Annotated

from fastapi import Depends

from app.stage_sessions.repository import StageSessionRepository
from app.stage_sessions.service import StageSessionRepositoryABC, StageSessionService


def make_stage_session_repository(
    repo: Annotated[StageSessionRepository, Depends()],
) -> StageSessionRepositoryABC:
    return repo


type StageSessionRepositoryDep = Annotated[
    StageSessionRepositoryABC,
    Depends(make_stage_session_repository),
]


def make_stage_session_service(
    repo: StageSessionRepositoryDep,
) -> StageSessionService:
    return StageSessionService(repo)


type StageSessionServiceDep = Annotated[
    StageSessionService,
    Depends(make_stage_session_service),
]
