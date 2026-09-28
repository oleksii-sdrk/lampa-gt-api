from app.cars.schemas import CarPublicDTO
from app.manufacturers.schemas import ManufacturerPublicDTO


class ManufacturerViewDTO(ManufacturerPublicDTO):
    car_list: list[CarPublicDTO]
