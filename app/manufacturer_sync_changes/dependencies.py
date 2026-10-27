from typing import Annotated

from fastapi import Depends

from app.images.dependencies import ImageServiceDep
from app.manufacturer_sync_changes.repository import (
    ManufacturerSyncChangeRepository,
)
from app.manufacturer_sync_changes.service import (
    ManufacturerSyncChangeService,
)
from app.manufacturers.dependencies import ManufacturerRepositoryDep


def make_manufacturer_sync_change_service(
    changes: Annotated[ManufacturerSyncChangeRepository, Depends()],
    manufacturers: ManufacturerRepositoryDep,
    images: ImageServiceDep,
) -> ManufacturerSyncChangeService:
    return ManufacturerSyncChangeService(changes, manufacturers, images)


type ManufacturerSyncChangeServiceDep = Annotated[
    ManufacturerSyncChangeService,
    Depends(make_manufacturer_sync_change_service),
]
