from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, status

from app.auth.dependencies import verify_admin
from app.core.schemas.base import BaseIdsDTO
from app.track_layout_sync_changes.dependencies import (
    TrackLayoutSyncChangeServiceDep,
)
from app.track_layout_sync_changes.schemas import (
    TrackLayoutSyncApproveDTO,
    TrackLayoutSyncChangeViewDTO,
)
from app.track_layouts.schemas import TrackLayoutReadDTO

track_layout_sync_change_router = APIRouter(
    prefix="/track-layout-sync-changes",
    tags=["Track layout sync changes"],
    dependencies=[Depends(verify_admin)],
)


@track_layout_sync_change_router.get("/", status_code=status.HTTP_200_OK)
async def get_track_layout_sync_changes(
    service: TrackLayoutSyncChangeServiceDep,
) -> list[TrackLayoutSyncChangeViewDTO]:
    return await service.get_many()


@track_layout_sync_change_router.post(
    "/approve", status_code=status.HTTP_200_OK
)
async def approve_track_layout_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: TrackLayoutSyncChangeServiceDep,
) -> list[TrackLayoutReadDTO]:
    return await service.approve_many(ids=payload.ids)


@track_layout_sync_change_router.post(
    "/reject", status_code=status.HTTP_200_OK
)
async def reject_track_layout_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: TrackLayoutSyncChangeServiceDep,
) -> list[TrackLayoutSyncChangeViewDTO]:
    return await service.reject_many(ids=payload.ids)


@track_layout_sync_change_router.post(
    "/{id}/approve", status_code=status.HTTP_200_OK
)
async def approve_track_layout_sync_change(
    id: Annotated[UUID, Path()],
    payload: Annotated[TrackLayoutSyncApproveDTO, Body()],
    service: TrackLayoutSyncChangeServiceDep,
) -> TrackLayoutReadDTO:
    return await service.approve_one(id=id, payload=payload)


@track_layout_sync_change_router.post(
    "/{id}/reject", status_code=status.HTTP_200_OK
)
async def reject_track_layout_sync_change(
    id: Annotated[UUID, Path()],
    service: TrackLayoutSyncChangeServiceDep,
) -> TrackLayoutSyncChangeViewDTO:
    return await service.reject_one(id=id)
