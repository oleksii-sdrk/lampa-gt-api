from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from fastapi.exceptions import HTTPException
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import (
    CurrentUser,
    get_current_user_id,
    verify_authorized,
)
from app.security.csrf import verify_csrf
from app.users.dependencies import UserServiceDep
from app.users.schemas import UserReadDTO, UserUpdateDTO

users_router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


class GetUsersQuery(BaseModel):
    limit: NonNegativeInt = 100
    offset: NonNegativeInt = 0


_USER_NOT_FOUND = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="User not found",
)


@users_router.get("/current")
async def get_current(user: CurrentUser) -> UserReadDTO:
    return user


@users_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_users(
    q: Annotated[GetUsersQuery, Query()],
    service: UserServiceDep,
) -> list[UserReadDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
    )


@users_router.get(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_user(
    user_id: Annotated[UUID, Path()],
    service: UserServiceDep,
) -> UserReadDTO:
    result = await service.get_one(id=user_id)

    if result is None:
        raise _USER_NOT_FOUND

    return result


@users_router.patch(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(verify_csrf),
        Depends(verify_authorized),
    ],
)
async def update_user(
    user_id: Annotated[UUID, Path()],
    payload: Annotated[UserUpdateDTO, Body()],
    service: UserServiceDep,
) -> UUID:
    result = await service.update_one(id=user_id, payload=payload)

    if result is None:
        raise _USER_NOT_FOUND

    return result


@users_router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(verify_csrf),
        Depends(verify_authorized),
    ],
)
async def delete_user(
    user_id: Annotated[UUID, Path()],
    service: UserServiceDep,
) -> UUID:
    result = await service.delete_one(id=user_id)

    if result is None:
        raise _USER_NOT_FOUND

    return result
