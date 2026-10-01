from uuid import UUID

from pydantic import NonNegativeFloat, NonNegativeInt, PositiveInt, computed_field

from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.schemas.base import BaseDTO, IDMixin, NonEmptyString, TimestampMixin

_MAP_COUNTRY_TO_REGION: dict[str, str] = {
    "at": "Europe",
    "cz": "Europe",
    "de": "Europe",
    "fr": "Europe",
    "gb": "Europe",
    "it": "Europe",
    "se": "Europe",
    "cn": "Asia",
    "jp": "Asia",
    "kr": "Asia",
    "us": "America",
}


class CarCoreDTO(BaseDTO):
    model: NonEmptyString
    tagline: str
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString
    description: NonEmptyString
    country: NonEmptyString
    engines: PositiveInt
    pp: NonNegativeFloat | None = None
    displacement: NonNegativeInt | None = None
    max_power: NonEmptyString | None = None
    max_torque: NonEmptyString | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None

    @computed_field
    def region(self) -> str:
        return _MAP_COUNTRY_TO_REGION.get(self.country, "")


class CarBaseDTO(CarCoreDTO):
    external_id: PositiveInt
    manufacturer_id: UUID


class CarCreateDTO(CarBaseDTO):
    pass


class CarReadDTO(IDMixin, TimestampMixin, CarBaseDTO):
    pass


class CarPublicDTO(IDMixin, TimestampMixin, CarCoreDTO):
    pass


class CarUpdateDTO(BaseDTO):
    manufacturer_id: UUID | None = None
    model: NonEmptyString | None = None
    tagline: str | None = None
    thumbnail_url: NonEmptyString | None = None
    details_url: NonEmptyString | None = None
    description: NonEmptyString | None = None
    country: NonEmptyString | None = None
    pp: NonNegativeFloat | None = None
    engines: PositiveInt | None = None
    displacement: NonNegativeInt | None = None
    max_power: NonEmptyString | None = None
    max_torque: NonEmptyString | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None
