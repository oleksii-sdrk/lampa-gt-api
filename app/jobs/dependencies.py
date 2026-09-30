from typing import Annotated

from fastapi import Depends

from app.car_listings.repository import CarListingRepository
from app.cars.repository import CarRepository
from app.core.db.session import DBSessionBeforeResponseDep
from app.jobs.sync.catalog.service import CatalogSyncService
from app.jobs.sync.listings.service import ListingsSyncService
from app.manufacturers.repository import ManufacturerRepository
from app.track_layouts.repository import TrackLayoutRepository
from app.tracks.repository import TrackRepository

# Job repositories are built on the commit-before-response session (see
# app/core/db/session.py) instead of the request-scoped one the repositories
# get by default.


def make_manufacturer_repo(db: DBSessionBeforeResponseDep) -> ManufacturerRepository:
    return ManufacturerRepository(db)


def make_car_repo(db: DBSessionBeforeResponseDep) -> CarRepository:
    return CarRepository(db)


def make_track_repo(db: DBSessionBeforeResponseDep) -> TrackRepository:
    return TrackRepository(db)


def make_track_layout_repo(db: DBSessionBeforeResponseDep) -> TrackLayoutRepository:
    return TrackLayoutRepository(db)


def make_car_listing_repo(db: DBSessionBeforeResponseDep) -> CarListingRepository:
    return CarListingRepository(db)


def make_catalog_sync_service(
    manufacturer_repo: Annotated[
        ManufacturerRepository, Depends(make_manufacturer_repo)
    ],
    car_repo: Annotated[CarRepository, Depends(make_car_repo)],
    track_repo: Annotated[TrackRepository, Depends(make_track_repo)],
    track_layout_repo: Annotated[
        TrackLayoutRepository, Depends(make_track_layout_repo)
    ],
) -> CatalogSyncService:
    return CatalogSyncService(
        manufacturer_repo=manufacturer_repo,
        car_repo=car_repo,
        track_repo=track_repo,
        track_layout_repo=track_layout_repo,
    )


type CatalogSyncServiceDep = Annotated[
    CatalogSyncService, Depends(make_catalog_sync_service)
]


def make_listings_sync_service(
    listing_repo: Annotated[CarListingRepository, Depends(make_car_listing_repo)],
    car_repo: Annotated[CarRepository, Depends(make_car_repo)],
) -> ListingsSyncService:
    return ListingsSyncService(listing_repo=listing_repo, car_repo=car_repo)


type ListingsSyncServiceDep = Annotated[
    ListingsSyncService, Depends(make_listings_sync_service)
]
