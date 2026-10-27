from typing import Annotated

from fastapi import Depends

from app.car_sync_changes.repository import CarSyncChangeRepository
from app.car_sync_changes.service import CarSyncChangeService
from app.cars.dependencies import CarRepositoryDep
from app.catalog_images.dependencies import CatalogImageServiceDep


def make_car_sync_change_service(
    changes: Annotated[CarSyncChangeRepository, Depends()],
    cars: CarRepositoryDep,
    images: CatalogImageServiceDep,
) -> CarSyncChangeService:
    return CarSyncChangeService(changes, cars, images)


type CarSyncChangeServiceDep = Annotated[
    CarSyncChangeService, Depends(make_car_sync_change_service)
]
