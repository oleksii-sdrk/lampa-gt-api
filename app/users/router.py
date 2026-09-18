from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from fastapi.exceptions import HTTPException
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import CurrentUserId, get_current_user_id, verify_authorized
from app.security.csrf import verify_csrf
from app.users.dependencies import UserServiceDep
from app.users.schemas import (
    UserProfileBaseDTO,
    UserProfileCreateDTO,
    UserProfileReadDTO,
    UserProfileUpdateDTO,
)

users_router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


class GetUsersQuery(BaseModel):
    limit: NonNegativeInt = 100
    offset: NonNegativeInt = 0


_PROFILE_NOT_FOUND = HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="User profile not found",
)


@users_router.get("/current")
async def get_current(
    user_id: CurrentUserId,
    service: UserServiceDep,
) -> UserProfileReadDTO | None:
    # None means: authenticated, but hasn't completed their profile yet.
    return await service.get_one(id=user_id)


@users_router.post(
    "/current",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
async def create_current_profile(
    user_id: CurrentUserId,
    body: Annotated[UserProfileBaseDTO, Body()],
    service: UserServiceDep,
) -> UUID:
    payload = UserProfileCreateDTO(user_id=user_id, **body.model_dump())
    return await service.create_one(payload=payload)


@users_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_users(
    q: Annotated[GetUsersQuery, Query()],
    service: UserServiceDep,
) -> list[UserProfileReadDTO]:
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
) -> UserProfileReadDTO:
    result = await service.get_one(id=user_id)

    if result is None:
        raise _PROFILE_NOT_FOUND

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
    payload: Annotated[UserProfileUpdateDTO, Body()],
    service: UserServiceDep,
) -> UUID:
    result = await service.update_one(id=user_id, payload=payload)

    if result is None:
        raise _PROFILE_NOT_FOUND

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
        raise _PROFILE_NOT_FOUND

    return result
