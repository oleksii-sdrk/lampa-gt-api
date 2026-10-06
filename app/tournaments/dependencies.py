from typing import Annotated
from uuid import UUID

from fastapi import Depends, Path

from app.auth.dependencies import CurrentUserIdDep, verify_admin
from app.tournaments.exceptions import TournamentNotFoundError
from app.tournaments.repository import TournamentRepository
from app.tournaments.service import TournamentRepositoryABC, TournamentService
from app.user_profiles.dependencies import UserProfileServiceDep


def make_tournament_repository(
    repo: Annotated[TournamentRepository, Depends()],
) -> TournamentRepositoryABC:
    return repo


type TournamentRepositoryDep = Annotated[
    TournamentRepositoryABC,
    Depends(make_tournament_repository),
]


def make_tournament_service(repo: TournamentRepositoryDep) -> TournamentService:
    return TournamentService(repo)


type TournamentServiceDep = Annotated[
    TournamentService,
    Depends(make_tournament_service),
]


async def verify_organizer(
    tournament_id: Annotated[UUID, Path()],
    current_user_id: CurrentUserIdDep,
    service: TournamentServiceDep,
    profile_service: UserProfileServiceDep,
) -> None:
    """Lets only the tournament's organizer or an admin through.

    Every mutating route of a tournament and of its stages and sessions lives
    under `/tournaments/{tournament_id}`, so this one guard covers all of them.
    """
    tournament = await service.get_one(id=tournament_id)

    if tournament is None:
        raise TournamentNotFoundError()

    if tournament.organizer_id == current_user_id:
        return

    await verify_admin(user_id=current_user_id, service=profile_service)
