from typing import Annotated

from fastapi import Depends

from app.user_profiles.repository import UserProfileRepository
from app.user_profiles.service import (
    UserProfileRepositoryABC,
    UserProfileService,
)


def make_user_profile_repository(
    repo: Annotated[UserProfileRepository, Depends()],
) -> UserProfileRepositoryABC:
    return repo


type UserProfileRepositoryDep = Annotated[
    UserProfileRepositoryABC,
    Depends(make_user_profile_repository),
]


def make_user_profile_service(
    repo: UserProfileRepositoryDep,
) -> UserProfileService:
    return UserProfileService(repo)


type UserProfileServiceDep = Annotated[
    UserProfileService,
    Depends(make_user_profile_service),
]
