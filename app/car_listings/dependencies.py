from typing import Annotated

from fastapi import Depends

from app.car_listings.model import CarListing
from app.car_listings.repository import CarListingRepository
from app.car_listings.schemas import CarListingCreateDTO, CarListingUpdateDTO
from app.car_listings.service import CarListingService
from app.core.repositories.base import AbstractRepository


def make_car_listing_repository(
    repo: Annotated[CarListingRepository, Depends()],
) -> AbstractRepository[CarListing, CarListingCreateDTO, CarListingUpdateDTO]:
    return repo


type CarListingRepositoryDep = Annotated[
    AbstractRepository[CarListing, CarListingCreateDTO, CarListingUpdateDTO],
    Depends(make_car_listing_repository),
]


def make_car_listing_service(repo: CarListingRepositoryDep) -> CarListingService:
    return CarListingService(repo)


type CarListingServiceDep = Annotated[
    CarListingService,
    Depends(make_car_listing_service),
]
