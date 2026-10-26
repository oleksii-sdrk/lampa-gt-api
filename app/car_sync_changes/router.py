from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, status

from app.auth.dependencies import verify_admin
from app.car_sync_changes.dependencies import CarSyncChangeServiceDep
from app.car_sync_changes.schemas import (
    CarSyncApproveDTO,
    CarSyncChangeViewDTO,
)
from app.cars.schemas import CarReadDTO
from app.core.schemas.base import BaseIdsDTO

car_sync_change_router = APIRouter(
    prefix="/car-sync-changes",
    tags=["Car sync changes"],
    dependencies=[Depends(verify_admin)],
)


@car_sync_change_router.get("/", status_code=status.HTTP_200_OK)
async def get_car_sync_changes(
    service: CarSyncChangeServiceDep,
) -> list[CarSyncChangeViewDTO]:
    return await service.get_many()


@car_sync_change_router.post("/approve", status_code=status.HTTP_200_OK)
async def approve_car_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: CarSyncChangeServiceDep,
) -> list[CarReadDTO]:
    return await service.approve_many(ids=payload.ids)


@car_sync_change_router.post("/reject", status_code=status.HTTP_200_OK)
async def reject_car_sync_changes(
    payload: Annotated[BaseIdsDTO, Body()],
    service: CarSyncChangeServiceDep,
) -> list[CarSyncChangeViewDTO]:
    return await service.reject_many(ids=payload.ids)


@car_sync_change_router.post("/{id}/approve", status_code=status.HTTP_200_OK)
async def approve_car_sync_change(
    id: Annotated[UUID, Path()],
    payload: Annotated[CarSyncApproveDTO, Body()],
    service: CarSyncChangeServiceDep,
) -> CarReadDTO:
    return await service.approve_one(id=id, payload=payload)


@car_sync_change_router.post("/{id}/reject", status_code=status.HTTP_200_OK)
async def reject_car_sync_change(
    id: Annotated[UUID, Path()],
    service: CarSyncChangeServiceDep,
) -> CarSyncChangeViewDTO:
    return await service.reject_one(id=id)
