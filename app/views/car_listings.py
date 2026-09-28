from app.car_listings.schemas import CarListingPublicDTO
from app.cars.schemas import CarPublicDTO


class CarListingViewDTO(CarListingPublicDTO):
    car: CarPublicDTO
