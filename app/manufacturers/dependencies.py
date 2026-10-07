from typing import Annotated

from fastapi import Depends

from app.manufacturers.repository import ManufacturerRepository
from app.manufacturers.service import (
    ManufacturerRepositoryABC,
    ManufacturerService,
)


def make_manufacturer_repository(
    repo: Annotated[ManufacturerRepository, Depends()],
) -> ManufacturerRepositoryABC:
    return repo


type ManufacturerRepositoryDep = Annotated[
    ManufacturerRepositoryABC,
    Depends(make_manufacturer_repository),
]


def make_manufacturer_service(
    repo: ManufacturerRepositoryDep,
) -> ManufacturerService:
    return ManufacturerService(repo)


type ManufacturerServiceDep = Annotated[
    ManufacturerService,
    Depends(make_manufacturer_service),
]
