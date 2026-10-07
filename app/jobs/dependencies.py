from typing import Annotated

from fastapi import Depends

from app.car_listings.repository import CarListingRepository
from app.cars.repository import CarRepository
from app.core.db.session import DBSessionBeforeResponseDep
from app.jobs.sync.listings.service import ListingsSyncService

# Job repositories are built on the commit-before-response session (see
# app/core/db/session.py) instead of the request-scoped one the repositories
# get by default.


def make_car_repo(db: DBSessionBeforeResponseDep) -> CarRepository:
    return CarRepository(db)


def make_car_listing_repo(
    db: DBSessionBeforeResponseDep,
) -> CarListingRepository:
    return CarListingRepository(db)


def make_listings_sync_service(
    listing_repo: Annotated[
        CarListingRepository, Depends(make_car_listing_repo)
    ],
    car_repo: Annotated[CarRepository, Depends(make_car_repo)],
) -> ListingsSyncService:
    return ListingsSyncService(listing_repo=listing_repo, car_repo=car_repo)


type ListingsSyncServiceDep = Annotated[
    ListingsSyncService, Depends(make_listings_sync_service)
]
