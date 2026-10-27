from typing import Self
from uuid import UUID

from pydantic import (
    NonNegativeFloat,
    NonNegativeInt,
    PositiveInt,
    model_validator,
)

from app.cars.enums import Aspiration, CarCategory, CarGroup, DriveTrain
from app.core.schemas.base import (
    ArchivableMixin,
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)
from app.core.schemas.rules import check_rules, requires

# A value may lack its rpm, but an rpm needs its value.
_PAIRS = (
    ("hp_power", "hp_power_rpm"),
    ("max_torque", "max_torque_rpm"),
)

# What makes a car invalid, each on the field to blame. The same rules hold
# for a new car and for a patch: a patch leaves what it does not send as None,
# which breaks none of them.
_CAR_RULES = tuple(requires(value, when_set=rpm) for value, rpm in _PAIRS)


class CarBaseDTO(BaseDTO):
    external_id: PositiveInt
    manufacturer_id: UUID
    model: NonEmptyString
    is_vgt: bool
    pp: NonNegativeFloat
    displacement: NonNegativeInt | None = None
    hp_power: NonNegativeInt | None = None
    hp_power_rpm: NonNegativeInt | None = None
    max_torque: NonNegativeFloat | None = None
    max_torque_rpm: NonNegativeInt | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None


class CarCreateDTO(CarBaseDTO):
    @model_validator(mode="after")
    def _check_rules(self) -> Self:
        return check_rules(self, _CAR_RULES)


class CarReadDTO(IDMixin, TimestampMixin, ArchivableMixin, CarBaseDTO):
    category: CarCategory
    # None while the bucket has no image of the car.
    thumbnail_url: NonEmptyString | None
    details_url: NonEmptyString


class CarPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, CarBaseDTO):
    category: CarCategory
    thumbnail_url: NonEmptyString | None
    details_url: NonEmptyString


class CarUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset(
        {
            "displacement",
            "hp_power",
            "hp_power_rpm",
            "max_torque",
            "max_torque_rpm",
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

    external_id: PositiveInt | None = None
    manufacturer_id: UUID | None = None
    model: NonEmptyString | None = None
    pp: NonNegativeFloat | None = None
    displacement: NonNegativeInt | None = None
    hp_power: NonNegativeInt | None = None
    hp_power_rpm: NonNegativeInt | None = None
    max_torque: NonNegativeFloat | None = None
    max_torque_rpm: NonNegativeInt | None = None
    is_vgt: bool | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None
    price: NonNegativeInt | None = None
    is_archived: bool | None = None

    # A pair is patched as a whole: a lone half could contradict the stored
    # other half, which is unknown here.
    @model_validator(mode="after")
    def _pairs_are_sent_together(self) -> Self:
        sent = self.model_fields_set

        for value, rpm in _PAIRS:
            if (value in sent) != (rpm in sent):
                raise ValueError(f"{value} must be sent together with {rpm}")

        return self

    @model_validator(mode="after")
    def _check_rules(self) -> Self:
        return check_rules(self, _CAR_RULES)
