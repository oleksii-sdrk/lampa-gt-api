from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, status

from app.auth.dependencies import verify_admin
from app.core.schemas.base import BaseIdsDTO
from app.track_sync_changes.dependencies import TrackSyncChangeServiceDep
from app.track_sync_changes.schemas import (
    TrackSyncApproveDTO,
    TrackSyncChangeViewDTO,
)
from app.tracks.schemas import TrackReadDTO

track_sync_change_router = APIRouter(
    prefix="/track-sync-changes",
    tags=["Track sync changes"],
    dependencies=[Depends(verify_admin)],
)


@track_sync_change_router.get("/", status_code=status.HTTP_200_OK)
async def get_track_sync_changes(
    service: TrackSyncChangeServiceDep,
) -> list[TrackSyncChangeViewDTO]:
    return await service.get_many()


@track_sync_change_router.post("/approve", status_code=status.HTTP_200_OK)
async def approve_track_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: TrackSyncChangeServiceDep,
) -> list[TrackReadDTO]:
    return await service.approve_many(ids=payload.ids)


@track_sync_change_router.post("/reject", status_code=status.HTTP_200_OK)
async def reject_track_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: TrackSyncChangeServiceDep,
) -> list[TrackSyncChangeViewDTO]:
    return await service.reject_many(ids=payload.ids)


@track_sync_change_router.post("/{id}/approve", status_code=status.HTTP_200_OK)
async def approve_track_sync_change(
    id: Annotated[UUID, Path()],
    payload: Annotated[TrackSyncApproveDTO, Body()],
    service: TrackSyncChangeServiceDep,
) -> TrackReadDTO:
    return await service.approve_one(id=id, payload=payload)


@track_sync_change_router.post("/{id}/reject", status_code=status.HTTP_200_OK)
async def reject_track_sync_change(
    id: Annotated[UUID, Path()],
    service: TrackSyncChangeServiceDep,
) -> TrackSyncChangeViewDTO:
    return await service.reject_one(id=id)
