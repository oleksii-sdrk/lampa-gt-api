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

from app.auth.dependencies import verify_admin
from app.catalog_images.dependencies import CatalogImageServiceDep
from app.catalog_images.kinds import TRACK_LOGO
from app.core.schemas.base import CatalogQuery
from app.tracks.dependencies import TrackServiceDep
from app.tracks.schemas import TrackCreateDTO, TrackReadDTO, TrackUpdateDTO
from app.views.tracks import TrackViewDTO

track_router = APIRouter(
    prefix="/tracks",
    tags=["Tracks"],
)


@track_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_tracks(
    q: Annotated[CatalogQuery, Query()],
    service: TrackServiceDep,
) -> list[TrackViewDTO]:
    return await service.get_many(limit=q.limit, offset=q.offset)


@track_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin)],
)
async def create_track(
    payload: Annotated[TrackCreateDTO, Body()],
    service: TrackServiceDep,
) -> TrackReadDTO:
    return await service.create_one(payload=payload)


@track_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
)
async def get_track(
    id: Annotated[UUID, Path()],
    service: TrackServiceDep,
) -> TrackViewDTO:
    return await service.get_one(id=id)


@track_router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_track(
    id: Annotated[UUID, Path()],
    payload: Annotated[TrackUpdateDTO, Body()],
    service: TrackServiceDep,
) -> TrackReadDTO:
    return await service.update_one(id=id, payload=payload)


@track_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_track(
    id: Annotated[UUID, Path()],
    service: TrackServiceDep,
) -> TrackReadDTO:
    return await service.delete_one(id=id)


# The bucket keeps one logo per track: a new one takes the
# old one's place.
@track_router.put(
    "/{id}/logo",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def upload_track_logo(
    id: Annotated[UUID, Path()],
    file: Annotated[UploadFile, File()],
    service: CatalogImageServiceDep,
) -> TrackReadDTO:
    row = await service.upload(TRACK_LOGO, id, file)
    return TrackReadDTO.model_validate(row)


@track_router.delete(
    "/{id}/logo",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_track_logo(
    id: Annotated[UUID, Path()],
    service: CatalogImageServiceDep,
) -> TrackReadDTO:
    row = await service.remove(TRACK_LOGO, id)
    return TrackReadDTO.model_validate(row)
