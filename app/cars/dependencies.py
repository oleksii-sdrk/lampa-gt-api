from typing import Annotated

from fastapi import Depends

from app.cars.model import Car
from app.cars.repository import CarRepository
from app.cars.schemas import CarCreateDTO, CarUpdateDTO
from app.cars.service import CarService
from app.core.repositories.base import AbstractRepository


def make_car_repository(
    repo: Annotated[CarRepository, Depends()],
) -> AbstractRepository[Car, CarCreateDTO, CarUpdateDTO]:
    return repo


type CarRepositoryDep = Annotated[
    AbstractRepository[Car, CarCreateDTO, CarUpdateDTO],
    Depends(make_car_repository),
]


def make_car_service(repo: CarRepositoryDep) -> CarService:
    return CarService(repo)


type CarServiceDep = Annotated[
    CarService,
    Depends(make_car_service),
]
