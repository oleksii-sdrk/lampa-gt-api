from typing import Annotated

from fastapi import Depends

from app.core.repositories.base import AbstractRepository
from app.manufacturers.model import Manufacturer
from app.manufacturers.repository import ManufacturerRepository
from app.manufacturers.schemas import ManufacturerCreateDTO, ManufacturerUpdateDTO
from app.manufacturers.service import ManufacturerService


def make_manufacturer_repository(
    repo: Annotated[ManufacturerRepository, Depends()],
) -> AbstractRepository[Manufacturer, ManufacturerCreateDTO, ManufacturerUpdateDTO]:
    return repo


type ManufacturerRepositoryDep = Annotated[
    AbstractRepository[Manufacturer, ManufacturerCreateDTO, ManufacturerUpdateDTO],
    Depends(make_manufacturer_repository),
]


def make_manufacturer_service(repo: ManufacturerRepositoryDep) -> ManufacturerService:
    return ManufacturerService(repo)


type ManufacturerServiceDep = Annotated[
    ManufacturerService,
    Depends(make_manufacturer_service),
]
