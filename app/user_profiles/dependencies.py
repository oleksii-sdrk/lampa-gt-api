from typing import Annotated

from fastapi import Depends

from app.core.repositories.base import AbstractRepository
from app.user_profiles.model import UserProfile
from app.user_profiles.repository import UserProfileRepository
from app.user_profiles.schemas import UserProfileCreateDTO, UserProfileUpdateDTO
from app.user_profiles.service import UserProfileService


def make_user_profile_repository(
    repo: Annotated[UserProfileRepository, Depends()],
) -> AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO]:
    return repo


type UserProfileRepositoryDep = Annotated[
    AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO],
    Depends(make_user_profile_repository),
]


def make_user_profile_service(repo: UserProfileRepositoryDep) -> UserProfileService:
    return UserProfileService(repo)


type UserProfileServiceDep = Annotated[
    UserProfileService,
    Depends(make_user_profile_service),
]
