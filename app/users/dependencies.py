from typing import Annotated

from fastapi import Depends

from app.users.repository import AbstractUserRepository, UserRepository
from app.users.service import UserService


def make_users_repository(
    repo: Annotated[UserRepository, Depends()],
) -> AbstractUserRepository:
    return repo


type UsersRepositoryDep = Annotated[
    AbstractUserRepository,
    Depends(make_users_repository),
]


def make_user_service(repo: UsersRepositoryDep) -> UserService:
    return UserService(repo)


type UserServiceDep = Annotated[UserService, Depends(make_user_service)]
