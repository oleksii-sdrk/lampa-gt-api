from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import (
    CurrentUserIdDep,
    get_current_user_id,
    verify_authorized,
)
from app.user_profiles.dependencies import UserProfileServiceDep
from app.user_profiles.exceptions import UserProfileNotFoundError
from app.user_profiles.schemas import (
    UserProfileBaseDTO,
    UserProfileCreateDTO,
    UserProfileReadDTO,
    UserProfileUpdateDTO,
)

user_profile_router = APIRouter(
    prefix="/user_profiles",
    tags=["User profiles"],
)


class GetUserProfilesQuery(BaseModel):
    limit: NonNegativeInt = 100
    offset: NonNegativeInt = 0


@user_profile_router.get("/current")
async def get_current(
    current_user_id: CurrentUserIdDep,
    service: UserProfileServiceDep,
) -> UserProfileReadDTO | None:
    # None means: authenticated, but hasn't completed their profile yet.
    return await service.get_one(id=current_user_id)


@user_profile_router.post(
    "/current",
    status_code=status.HTTP_201_CREATED,
)
async def create_current_user_profile(
    current_user_id: CurrentUserIdDep,
    body: Annotated[UserProfileBaseDTO, Body()],
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    payload = UserProfileCreateDTO(
        user_id=current_user_id,
        **body.model_dump(),
    )

    return await service.create_one(payload=payload)


@user_profile_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_user_profiles(
    q: Annotated[GetUserProfilesQuery, Query()],
    service: UserProfileServiceDep,
) -> list[UserProfileReadDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
    )


@user_profile_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_user_profile(
    id: Annotated[UUID, Path()],
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    result = await service.get_one(id=id)

    if result is None:
        raise UserProfileNotFoundError()

    return result


@user_profile_router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_authorized)],
)
async def update_user_profile(
    id: Annotated[UUID, Path()],
    payload: Annotated[UserProfileUpdateDTO, Body()],
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    result = await service.update_one(id=id, payload=payload)

    if result is None:
        raise UserProfileNotFoundError()

    return result


@user_profile_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_authorized)],
)
async def delete_user_profile(
    id: Annotated[UUID, Path()],
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    result = await service.delete_one(id=id)

    if result is None:
        raise UserProfileNotFoundError()

    return result
