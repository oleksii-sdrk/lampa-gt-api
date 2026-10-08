from pydantic import BaseModel

from app.core.schemas.base import (
    ArchivableMixin,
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
    brand: NonEmptyString
    logo_url: str
    country: Country


class ManufacturerCreateDTO(ManufacturerBaseDTO):
    pass


class ManufacturerReadDTO(
    IDMixin, TimestampMixin, ArchivableMixin, RegionMixin, ManufacturerBaseDTO
):
    pass


class ManufacturerPublicDTO(
    IDMixin, TimestampMixin, ArchivableMixin, RegionMixin, ManufacturerBaseDTO
):
    pass


class ManufacturerUpdateDTO(BasePatchDTO):
    brand: NonEmptyString | None = None
    logo_url: str | None = None
    country: Country | None = None
    is_archived: bool | None = None
