from pydantic import computed_field

from app.cars.schemas import CarPublicDTO
from app.manufacturers.schemas import ManufacturerPublicDTO


class ManufacturerViewDTO(ManufacturerPublicDTO):
    cars: list[CarPublicDTO]

    @computed_field
    def is_empty(self) -> bool:
        return not self.cars

    @computed_field
    def is_archived(self) -> bool:
        return bool(self.cars) and all(car.is_archived for car in self.cars)
