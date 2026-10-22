from typing import Self
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveInt,
    ValidationError,
    ValidationInfo,
    field_validator,
    model_validator,
)
from pydantic_core import InitErrorDetails, PydanticCustomError

from app.cars.enums import Aspiration, CarCategory, CarGroup, DriveTrain
from app.core.schemas.base import (
    ArchivableMixin,
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)


def _check_group_for_category(
    group: CarGroup | None, category: CarCategory | None
) -> CarGroup | None:
    # vgt cars may have any group or none.
    if category == CarCategory.ROAD and group is not None:
        raise ValueError("must be null for road cars")

    if category == CarCategory.GROUP and group is None:
        raise ValueError("required for group cars")

    return group


# A value may lack its rpm, but an rpm needs its value.
_PAIRS = (
    ("hp_power", "hp_power_rpm"),
    ("max_torque", "max_torque_rpm"),
)


class RpmNeedsValueMixin(BaseModel):
    # A model validator, unlike a field one, may point an error at any field:
    # here at the value, which is the one to fill in or the rpm to clear. The
    # error is built by hand, with its own `loc`, for a client to show it there.
    @model_validator(mode="after")
    def _value_required_by_rpm(self) -> Self:
        errors = [
            InitErrorDetails(
                type=PydanticCustomError(
                    "required_by_other_field",
                    "{field} is required when {other_field} is set",
                    {"field": value, "other_field": rpm},
                ),
                loc=(value,),
                input=None,
            )
            for value, rpm in _PAIRS
            if getattr(self, value) is None and getattr(self, rpm) is not None
        ]

        if errors:
            raise ValidationError.from_exception_data(
                type(self).__name__, errors
            )

        return self


class CarBaseDTO(BaseDTO):
    external_id: PositiveInt
    manufacturer_id: UUID
    model: NonEmptyString
    category: CarCategory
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


class CarCreateDTO(RpmNeedsValueMixin, CarBaseDTO):
    # Validated even when omitted, so a group car without `group` is rejected.
    group: CarGroup | None = Field(default=None, validate_default=True)

    # `category` is declared before `group`, so it is already validated here;
    # if it failed, it is missing from `info.data` and the check is skipped.
    @field_validator("group", mode="after")
    @classmethod
    def _group_matches_category(
        cls, value: CarGroup | None, info: ValidationInfo
    ) -> CarGroup | None:
        return _check_group_for_category(value, info.data.get("category"))


class CarReadDTO(IDMixin, TimestampMixin, ArchivableMixin, CarBaseDTO):
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString


class CarPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, CarBaseDTO):
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString


class CarUpdateDTO(RpmNeedsValueMixin, BasePatchDTO):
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

    # `group` is checked only against a `category` sent in the same patch.
    @field_validator("group", mode="after")
    @classmethod
    def _group_matches_category(
        cls, value: CarGroup | None, info: ValidationInfo
    ) -> CarGroup | None:
        return _check_group_for_category(value, info.data.get("category"))

    @model_validator(mode="after")
    def _complete_group_for_category(self) -> CarUpdateDTO:
        sent = self.model_fields_set

        # The group is validated against the category, so it cannot be
        # changed without it.
        if "group" in sent and "category" not in sent:
            raise ValueError("group must be sent together with category")

        if "group" in sent:
            return self

        # The stored group is unknown here, so a road car drops it and a
        # group car must bring one.
        if self.category == CarCategory.ROAD:
            self.group = None
        elif self.category == CarCategory.GROUP:
            raise ValueError("group must be sent with category 'group'")

        return self

    # A pair is patched as a whole: a lone half could contradict the stored
    # other half, which is unknown here.
    @model_validator(mode="after")
    def _pairs_are_sent_together(self) -> CarUpdateDTO:
        sent = self.model_fields_set

        for value, rpm in _PAIRS:
            if (value in sent) != (rpm in sent):
                raise ValueError(f"{value} must be sent together with {rpm}")

        return self
