from uuid import UUID

from pydantic import NonNegativeFloat, NonNegativeInt, PositiveInt

from app.cars.enums import Aspiration, CarCategory, CarGroup, DriveTrain
from app.core.schemas.base import (
    ArchivableMixin,
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)


class CarCoreDTO(BaseDTO):
    model: NonEmptyString
    tagline: str
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString
    description: NonEmptyString
    category: CarCategory
    engines: PositiveInt
    pp: NonNegativeFloat | None = None
    displacement: NonNegativeInt | None = None
    hp_power: NonNegativeInt | None = None
    bhp_power: NonEmptyString | None = None
    max_torque: NonEmptyString | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None


class CarBaseDTO(CarCoreDTO):
    external_id: PositiveInt
    manufacturer_id: UUID


class CarCreateDTO(CarBaseDTO):
    pass


class CarReadDTO(IDMixin, TimestampMixin, ArchivableMixin, CarBaseDTO):
    pass


class CarPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, CarCoreDTO):
    pass


class CarUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset(
        {
            "pp",
            "displacement",
            "hp_power",
            "bhp_power",
            "max_torque",
            "group",
            "drivetrain",
            "aspiration",
            "weight",
            "length",
            "width",
            "height",
            "price",
        }
    )

    manufacturer_id: UUID | None = None
    model: NonEmptyString | None = None
    tagline: str | None = None
    thumbnail_url: NonEmptyString | None = None
    details_url: NonEmptyString | None = None
    description: NonEmptyString | None = None
    pp: NonNegativeFloat | None = None
    engines: PositiveInt | None = None
    displacement: NonNegativeInt | None = None
    hp_power: NonNegativeInt | None = None
    bhp_power: NonEmptyString | None = None
    max_torque: NonEmptyString | None = None
    category: CarCategory | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None
    is_archived: bool | None = None
