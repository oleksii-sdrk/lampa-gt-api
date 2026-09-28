from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import (
    verify_admin,
)
from app.cars.dependencies import CarServiceDep
from app.cars.exceptions import CarNotFoundError
from app.cars.schemas import CarCreateDTO, CarReadDTO, CarUpdateDTO
from app.views.cars import CarViewDTO

car_router = APIRouter(
    prefix="/cars",
    tags=["Cars"],
)


class GetCarsQuery(BaseModel):
    limit: NonNegativeInt = 20
    offset: NonNegativeInt = 0


@car_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_cars(
    q: Annotated[GetCarsQuery, Query()],
    service: CarServiceDep,
) -> list[CarViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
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
    "/{car_id}",
    status_code=status.HTTP_200_OK,
)
async def get_car(
    car_id: Annotated[UUID, Path()],
    service: CarServiceDep,
) -> CarViewDTO:
    result = await service.get_one(id=car_id)

    if result is None:
        raise CarNotFoundError()

    return result


@car_router.patch(
    "/{car_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_car(
    car_id: Annotated[UUID, Path()],
    payload: Annotated[CarUpdateDTO, Body()],
    service: CarServiceDep,
) -> CarReadDTO:
    result = await service.update_one(id=car_id, payload=payload)

    if result is None:
        raise CarNotFoundError()

    return result


@car_router.delete(
    "/{car_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_car(
    car_id: Annotated[UUID, Path()],
    service: CarServiceDep,
) -> CarReadDTO:
    result = await service.delete_one(id=car_id)

    if result is None:
        raise CarNotFoundError()

    return result
