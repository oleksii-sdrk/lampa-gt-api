from typing import Annotated

from fastapi import Depends

from app.car_listings.repository import CarListingRepository
from app.car_listings.service import CarListingRepositoryABC, CarListingService


def make_car_listing_repository(
    repo: Annotated[CarListingRepository, Depends()],
) -> CarListingRepositoryABC:
    return repo


type CarListingRepositoryDep = Annotated[
    CarListingRepositoryABC,
    Depends(make_car_listing_repository),
]


def make_car_listing_service(
    repo: CarListingRepositoryDep,
) -> CarListingService:
    return CarListingService(repo)


type CarListingServiceDep = Annotated[
    CarListingService,
    Depends(make_car_listing_service),
]
