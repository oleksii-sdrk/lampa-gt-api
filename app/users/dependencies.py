from typing import Annotated

from fastapi import Depends

from app.core.repositories.base import AbstractRepository
from app.users.model import UserProfile
from app.users.repository import UserProfileRepository
from app.users.schemas import UserProfileCreateDTO, UserProfileUpdateDTO
from app.users.service import UserService


def make_users_repository(
    repo: Annotated[UserProfileRepository, Depends()],
) -> AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO]:
    return repo


type UsersRepositoryDep = Annotated[
    AbstractRepository[UserProfile, UserProfileCreateDTO, UserProfileUpdateDTO],
    Depends(make_users_repository),
]


def make_user_service(repo: UsersRepositoryDep) -> UserService:
    return UserService(repo)


type UserServiceDep = Annotated[UserService, Depends(make_user_service)]
