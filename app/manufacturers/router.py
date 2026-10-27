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
from app.catalog_images.kinds import MANUFACTURER_LOGO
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
    return await service.get_many(limit=q.limit, offset=q.offset)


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


# The bucket keeps one logo per manufacturer: a new one takes the
# old one's place.
@manufacturer_router.put(
    "/{id}/logo",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def upload_manufacturer_logo(
    id: Annotated[UUID, Path()],
    file: Annotated[UploadFile, File()],
    service: CatalogImageServiceDep,
) -> ManufacturerReadDTO:
    row = await service.upload(MANUFACTURER_LOGO, id, file)
    return ManufacturerReadDTO.model_validate(row)


@manufacturer_router.delete(
    "/{id}/logo",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_manufacturer_logo(
    id: Annotated[UUID, Path()],
    service: CatalogImageServiceDep,
) -> ManufacturerReadDTO:
    row = await service.remove(MANUFACTURER_LOGO, id)
    return ManufacturerReadDTO.model_validate(row)
