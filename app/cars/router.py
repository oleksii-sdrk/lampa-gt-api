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

from app.auth.dependencies import (
    verify_admin,
)
from app.cars.dependencies import CarServiceDep
from app.cars.schemas import CarCreateDTO, CarReadDTO, CarUpdateDTO
from app.catalog_images.dependencies import CatalogImageServiceDep
from app.catalog_images.kinds import CAR_IMAGE
from app.core.schemas.base import CatalogQuery, FilterQuery
from app.views.cars import CarViewDTO


class CarQuery(CatalogQuery, FilterQuery): ...


car_router = APIRouter(
    prefix="/cars",
    tags=["Cars"],
)


@car_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_cars(
    q: Annotated[CarQuery, Query()],
    service: CarServiceDep,
) -> list[CarViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
        include_archived=q.include_archived,
    )


@car_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin)],
)
async def create_car(
    payload: Annotated[CarCreateDTO, Body()],
    service: CarServiceDep,
) -> CarReadDTO:
    return await service.create_one(payload=payload)


@car_router.get(
    "/{id}",
    status_code=status.HTTP_200_OK,
)
async def get_car(
    id: Annotated[UUID, Path()],
    service: CarServiceDep,
) -> CarViewDTO:
    return await service.get_one(id=id)


@car_router.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_car(
    id: Annotated[UUID, Path()],
    payload: Annotated[CarUpdateDTO, Body()],
    service: CarServiceDep,
) -> CarReadDTO:
    return await service.update_one(id=id, payload=payload)


@car_router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_car(
    id: Annotated[UUID, Path()],
    service: CarServiceDep,
) -> CarReadDTO:
    return await service.delete_one(id=id)


# The bucket keeps one image per car: a new one takes the
# old one's place.
@car_router.put(
    "/{id}/image",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def upload_car_image(
    id: Annotated[UUID, Path()],
    file: Annotated[UploadFile, File()],
    service: CatalogImageServiceDep,
) -> CarReadDTO:
    row = await service.upload(CAR_IMAGE, id, file)
    return CarReadDTO.model_validate(row)


@car_router.delete(
    "/{id}/image",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_car_image(
    id: Annotated[UUID, Path()],
    service: CatalogImageServiceDep,
) -> CarReadDTO:
    row = await service.remove(CAR_IMAGE, id)
    return CarReadDTO.model_validate(row)
