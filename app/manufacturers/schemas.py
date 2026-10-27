from pydantic import BaseModel, PositiveInt

from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)
from app.manufacturers.enums import Country, Region


class RegionMixin(BaseModel):
    region: Region


class ManufacturerBaseDTO(BaseDTO):
    external_id: PositiveInt
    brand: NonEmptyString
    country: Country


class ManufacturerCreateDTO(ManufacturerBaseDTO):
    pass


class ManufacturerReadDTO(
    IDMixin, TimestampMixin, RegionMixin, ManufacturerBaseDTO
):
    # None while the bucket has no logo of the manufacturer.
    logo_url: NonEmptyString | None


class ManufacturerPublicDTO(
    IDMixin, TimestampMixin, RegionMixin, ManufacturerBaseDTO
):
    logo_url: NonEmptyString | None


class ManufacturerUpdateDTO(BasePatchDTO):
    external_id: PositiveInt | None = None
    brand: NonEmptyString | None = None
    country: Country | None = None
