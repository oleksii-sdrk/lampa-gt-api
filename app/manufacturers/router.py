from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status

from app.auth.dependencies import verify_admin
from app.core.schemas.base import CatalogQuery
from app.manufacturers.dependencies import ManufacturerServiceDep
from app.manufacturers.schemas import (
    ManufacturerCreateDTO,
    ManufacturerReadDTO,
    ManufacturerUpdateDTO,
)
from app.views.manufacturers import ManufacturerViewDTO

manufacturer_router = APIRouter(
    prefix="/manufacturers",
    tags=["Manufacturers"],
)


@manufacturer_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_manufacturers(
    q: Annotated[CatalogQuery, Query()],
    service: ManufacturerServiceDep,
) -> list[ManufacturerViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
        include_archived=q.include_archived,
    )


@manufacturer_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin)],
)
async def create_manufacturer(
    payload: Annotated[ManufacturerCreateDTO, Body()],
    service: ManufacturerServiceDep,
) -> ManufacturerReadDTO:
    return await service.create_one(payload=payload)


@manufacturer_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
)
async def get_manufacturer(
    id: Annotated[UUID, Path()],
    service: ManufacturerServiceDep,
) -> ManufacturerViewDTO:
    return await service.get_one(id=id)


@manufacturer_router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_manufacturer(
    id: Annotated[UUID, Path()],
    payload: Annotated[ManufacturerUpdateDTO, Body()],
    service: ManufacturerServiceDep,
) -> ManufacturerReadDTO:
    return await service.update_one(id=id, payload=payload)


@manufacturer_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_manufacturer(
    id: Annotated[UUID, Path()],
    service: ManufacturerServiceDep,
) -> ManufacturerReadDTO:
    return await service.delete_one(id=id)
