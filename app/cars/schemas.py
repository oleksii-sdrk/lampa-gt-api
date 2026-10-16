from uuid import UUID

from pydantic import (
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveInt,
    ValidationInfo,
    field_validator,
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


def _check_group_for_category(
    group: CarGroup | None, category: CarCategory | None
) -> CarGroup | None:
    # vgt cars may have any group or none.
    if category == CarCategory.ROAD and group is not None:
        raise ValueError("must be null for road cars")

    if category == CarCategory.GROUP and group is None:
        raise ValueError("required for group cars")

    return group


class CarCoreDTO(BaseDTO):
    model: NonEmptyString
    tagline: str
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString
    description: NonEmptyString
    category: CarCategory
    engines: PositiveInt
    pp: NonNegativeFloat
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
    pass


class CarPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, CarCoreDTO):
    pass


class CarUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset(
        {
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
