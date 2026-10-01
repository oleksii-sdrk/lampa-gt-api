from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import verify_admin
from app.track_layouts.dependencies import TrackLayoutServiceDep
from app.track_layouts.exceptions import TrackLayoutNotFoundError
from app.track_layouts.schemas import (
    TrackLayoutCreateDTO,
    TrackLayoutReadDTO,
    TrackLayoutUpdateDTO,
)
from app.views.track_layouts import TrackLayoutViewDTO

track_layout_router = APIRouter(
    prefix="/track_layouts",
    tags=["Track layouts"],
)


class GetTrackLayoutsQuery(BaseModel):
    limit: NonNegativeInt = 20
    offset: NonNegativeInt = 0


@track_layout_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_track_layouts(
    q: Annotated[GetTrackLayoutsQuery, Query()],
    service: TrackLayoutServiceDep,
) -> list[TrackLayoutViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
    )


@track_layout_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin)],
)
async def create_track_layout(
    payload: Annotated[TrackLayoutCreateDTO, Body()],
    service: TrackLayoutServiceDep,
) -> TrackLayoutReadDTO:
    return await service.create_one(payload=payload)


@track_layout_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
)
async def get_track_layout(
    id: Annotated[UUID, Path()],
    service: TrackLayoutServiceDep,
) -> TrackLayoutViewDTO:
    result = await service.get_one(id=id)

    if result is None:
        raise TrackLayoutNotFoundError()

    return result


@track_layout_router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_track_layout(
    id: Annotated[UUID, Path()],
    payload: Annotated[TrackLayoutUpdateDTO, Body()],
    service: TrackLayoutServiceDep,
) -> TrackLayoutReadDTO:
    result = await service.update_one(id=id, payload=payload)

    if result is None:
        raise TrackLayoutNotFoundError()

    return result


@track_layout_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_track_layout(
    id: Annotated[UUID, Path()],
    service: TrackLayoutServiceDep,
) -> TrackLayoutReadDTO:
    result = await service.delete_one(id=id)

    if result is None:
        raise TrackLayoutNotFoundError()

    return result
