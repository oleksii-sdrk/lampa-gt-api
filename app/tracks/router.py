from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import verify_admin
from app.tracks.dependencies import TrackServiceDep
from app.tracks.exceptions import TrackNotFoundError
from app.tracks.schemas import TrackCreateDTO, TrackReadDTO, TrackUpdateDTO
from app.views.tracks import TrackViewDTO

track_router = APIRouter(
    prefix="/tracks",
    tags=["Tracks"],
)


class GetTracksQuery(BaseModel):
    limit: NonNegativeInt = 20
    offset: NonNegativeInt = 0


@track_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_tracks(
    q: Annotated[GetTracksQuery, Query()],
    service: TrackServiceDep,
) -> list[TrackViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
    )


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
    result = await service.get_one(id=id)

    if result is None:
        raise TrackNotFoundError()

    return result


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
    result = await service.update_one(id=id, payload=payload)

    if result is None:
        raise TrackNotFoundError()

    return result


@track_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_track(
    id: Annotated[UUID, Path()],
    service: TrackServiceDep,
) -> TrackReadDTO:
    result = await service.delete_one(id=id)

    if result is None:
        raise TrackNotFoundError()

    return result
