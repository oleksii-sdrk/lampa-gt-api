from typing import Annotated

from fastapi import Depends

from app.car_sync_changes.repository import CarSyncChangeRepository
from app.car_sync_changes.service import CarSyncChangeService
from app.cars.dependencies import CarRepositoryDep


def make_car_sync_change_service(
    changes: Annotated[CarSyncChangeRepository, Depends()],
    cars: CarRepositoryDep,
) -> CarSyncChangeService:
    return CarSyncChangeService(changes, cars)


type CarSyncChangeServiceDep = Annotated[
    CarSyncChangeService, Depends(make_car_sync_change_service)
]
