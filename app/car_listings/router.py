from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, Query, status
from pydantic import BaseModel, NonNegativeInt

from app.auth.dependencies import (
    verify_admin,
)
from app.car_listings.dependencies import CarListingServiceDep
from app.car_listings.exceptions import CarListingNotFoundError
from app.car_listings.schemas import (
    CarListingCreateDTO,
    CarListingReadDTO,
    CarListingUpdateDTO,
)
from app.views.car_listings import CarListingViewDTO

car_listing_router = APIRouter(
    prefix="/car-listings",
    tags=["Car listings"],
)


class GetCarListingsQuery(BaseModel):
    limit: NonNegativeInt = 20
    offset: NonNegativeInt = 0


@car_listing_router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_car_listings(
    q: Annotated[GetCarListingsQuery, Query()],
    service: CarListingServiceDep,
) -> list[CarListingViewDTO]:
    return await service.get_many(
        limit=q.limit,
        offset=q.offset,
    )


@car_listing_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin)],
)
async def create_car_listing(
    payload: Annotated[CarListingCreateDTO, Body()],
    service: CarListingServiceDep,
) -> CarListingReadDTO:
    return await service.create_one(payload=payload)


@car_listing_router.get(
    "/{car_id}",
    status_code=status.HTTP_200_OK,
)
async def get_car_listing(
    car_id: Annotated[UUID, Path()],
    service: CarListingServiceDep,
) -> CarListingViewDTO:
    result = await service.get_one(id=car_id)

    if result is None:
        raise CarListingNotFoundError()

    return result


@car_listing_router.patch(
    "/{car_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def update_car_listing(
    car_id: Annotated[UUID, Path()],
    payload: Annotated[CarListingUpdateDTO, Body()],
    service: CarListingServiceDep,
) -> CarListingReadDTO:
    result = await service.update_one(id=car_id, payload=payload)

    if result is None:
        raise CarListingNotFoundError()

    return result


@car_listing_router.delete(
    "/{car_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(verify_admin)],
)
async def delete_car_listing(
    car_id: Annotated[UUID, Path()],
    service: CarListingServiceDep,
) -> CarListingReadDTO:
    result = await service.delete_one(id=car_id)

    if result is None:
        raise CarListingNotFoundError()

    return result
