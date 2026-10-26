from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, status

from app.auth.dependencies import verify_admin
from app.core.schemas.base import BaseIdsDTO
from app.manufacturer_sync_changes.dependencies import (
    ManufacturerSyncChangeServiceDep,
)
from app.manufacturer_sync_changes.schemas import (
    ManufacturerSyncApproveDTO,
    ManufacturerSyncChangeViewDTO,
)
from app.manufacturers.schemas import ManufacturerReadDTO

manufacturer_sync_change_router = APIRouter(
    prefix="/manufacturer-sync-changes",
    tags=["Manufacturer sync changes"],
    dependencies=[Depends(verify_admin)],
)


@manufacturer_sync_change_router.get("/", status_code=status.HTTP_200_OK)
async def get_manufacturer_sync_changes(
    service: ManufacturerSyncChangeServiceDep,
) -> list[ManufacturerSyncChangeViewDTO]:
    return await service.get_many()


@manufacturer_sync_change_router.post(
    "/approve", status_code=status.HTTP_200_OK
)
async def approve_manufacturer_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: ManufacturerSyncChangeServiceDep,
) -> list[ManufacturerReadDTO]:
    return await service.approve_many(ids=payload.ids)


@manufacturer_sync_change_router.post(
    "/reject", status_code=status.HTTP_200_OK
)
async def reject_manufacturer_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: ManufacturerSyncChangeServiceDep,
) -> list[ManufacturerSyncChangeViewDTO]:
    return await service.reject_many(ids=payload.ids)


@manufacturer_sync_change_router.post(
    "/{id}/approve", status_code=status.HTTP_200_OK
)
async def approve_manufacturer_sync_change(
    id: Annotated[UUID, Path()],
    payload: Annotated[ManufacturerSyncApproveDTO, Body()],
    service: ManufacturerSyncChangeServiceDep,
) -> ManufacturerReadDTO:
    return await service.approve_one(id=id, payload=payload)


@manufacturer_sync_change_router.post(
    "/{id}/reject", status_code=status.HTTP_200_OK
)
async def reject_manufacturer_sync_change(
    id: Annotated[UUID, Path()],
    service: ManufacturerSyncChangeServiceDep,
) -> ManufacturerSyncChangeViewDTO:
    return await service.reject_one(id=id)
