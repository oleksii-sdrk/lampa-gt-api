from typing import Annotated

from fastapi import Depends

from app.cars.repository import CarRepository
from app.cars.service import CarRepositoryABC, CarService


def make_car_repository(
    repo: Annotated[CarRepository, Depends()],
) -> CarRepositoryABC:
    return repo


type CarRepositoryDep = Annotated[
    CarRepositoryABC,
    Depends(make_car_repository),
]


def make_car_service(repo: CarRepositoryDep) -> CarService:
    return CarService(repo)


type CarServiceDep = Annotated[
    CarService,
    Depends(make_car_service),
]
