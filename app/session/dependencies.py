from typing import Annotated

from fastapi import Depends

from app.session.repository import AbstractSessionRepository, SessionRepository
from app.session.service import SessionService


def make_sessions_repository(
    repo: Annotated[SessionRepository, Depends()],
) -> AbstractSessionRepository:
    return repo


type SessionsRepositoryDep = Annotated[
    AbstractSessionRepository,
    Depends(make_sessions_repository),
]


def make_session_service(repo: SessionsRepositoryDep) -> SessionService:
    return SessionService(repo)


type SessionServiceDep = Annotated[SessionService, Depends(make_session_service)]
