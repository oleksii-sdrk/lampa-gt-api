from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import (
    verify_admin,
)
from app.manufacturers.dependencies import ManufacturerServiceDep
from app.manufacturers.exceptions import ManufacturerNotFoundError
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


class GetManufacturersQuery(BaseModel):
    limit: NonNegativeInt = 20
    offset: NonNegativeInt = 0


@manufacturer_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_manufacturers(
    q: Annotated[GetManufacturersQuery, Query()],
    service: ManufacturerServiceDep,
) -> list[ManufacturerViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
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
    "/{manufacturer_id}",
    status_code=status.HTTP_200_OK,
)
async def get_manufacturer(
    manufacturer_id: Annotated[UUID, Path()],
    service: ManufacturerServiceDep,
) -> ManufacturerViewDTO:
    result = await service.get_one(id=manufacturer_id)

    if result is None:
        raise ManufacturerNotFoundError()

    return result


@manufacturer_router.patch(
    "/{manufacturer_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_manufacturer(
    manufacturer_id: Annotated[UUID, Path()],
    payload: Annotated[ManufacturerUpdateDTO, Body()],
    service: ManufacturerServiceDep,
) -> ManufacturerReadDTO:
    result = await service.update_one(id=manufacturer_id, payload=payload)

    if result is None:
        raise ManufacturerNotFoundError()

    return result


@manufacturer_router.delete(
    "/{manufacturer_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_manufacturer(
    manufacturer_id: Annotated[UUID, Path()],
    service: ManufacturerServiceDep,
) -> ManufacturerReadDTO:
    result = await service.delete_one(id=manufacturer_id)

    if result is None:
        raise ManufacturerNotFoundError()

    return result
