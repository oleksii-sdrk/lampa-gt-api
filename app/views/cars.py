from app.cars.schemas import CarPublicDTO
from app.manufacturers.schemas import ManufacturerPublicDTO


class CarViewDTO(CarPublicDTO):
    manufacturer: ManufacturerPublicDTO
