from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Body,
    Depends,
    File,
    Path,
    Query,
    UploadFile,
    status,
)

from app.auth.dependencies import (
    CurrentUserIdDep,
    get_current_user_id,
    verify_authorized,
)
from app.core.schemas.base import PaginationQuery
from app.images.dependencies import ImageServiceDep
from app.images.kinds import USER_AVATAR
from app.user_profiles.dependencies import UserProfileServiceDep
from app.user_profiles.schemas import (
    UserProfilePublicDTO,
    UserProfileReadDTO,
    UserProfileUpdateDTO,
)

user_profile_router = APIRouter(
    prefix="/user_profiles",
    tags=["User profiles"],
)


@user_profile_router.get("/current")
async def get_current(
    current_user_id: CurrentUserIdDep,
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    return await service.get_one(id=current_user_id)


@user_profile_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_user_profiles(
    q: Annotated[PaginationQuery, Query()],
    service: UserProfileServiceDep,
) -> list[UserProfilePublicDTO]:
    return await service.get_many(limit=q.limit, offset=q.offset)


@user_profile_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(get_current_user_id)],
)
async def get_user_public_profile(
    id: Annotated[UUID, Path()],
    service: UserProfileServiceDep,
) -> UserProfilePublicDTO:
    return await service.get_one_public(id=id)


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
    return await service.update_one(id=id, payload=payload)


@user_profile_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_authorized)],
)
async def delete_user_profile(
    id: Annotated[UUID, Path()],
    service: UserProfileServiceDep,
) -> UserProfileReadDTO:
    return await service.delete_one(id=id)


# The bucket keeps one avatar per user: a new one takes the old one's place.
@user_profile_router.put(
    "/{id}/avatar",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_authorized)],
)
async def upload_user_avatar(
    id: Annotated[UUID, Path()],
    file: Annotated[UploadFile, File()],
    service: ImageServiceDep,
) -> UserProfileReadDTO:
    row = await service.upload(USER_AVATAR, id, file)
    return UserProfileReadDTO.model_validate(row)


@user_profile_router.delete(
    "/{id}/avatar",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_authorized)],
)
async def delete_user_avatar(
    id: Annotated[UUID, Path()],
    service: ImageServiceDep,
) -> UserProfileReadDTO:
    row = await service.remove(USER_AVATAR, id)
    return UserProfileReadDTO.model_validate(row)
