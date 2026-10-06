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


class ManufacturerCoreDTO(BaseDTO):
    brand: NonEmptyString
    logo_url: str
    country: Country


class ManufacturerBaseDTO(ManufacturerCoreDTO):
    external_id: int


class ManufacturerCreateDTO(ManufacturerBaseDTO):
    pass


class ManufacturerReadDTO(
    IDMixin, TimestampMixin, ArchivableMixin, RegionMixin, ManufacturerBaseDTO
):
    pass


class ManufacturerPublicDTO(
    IDMixin, TimestampMixin, ArchivableMixin, RegionMixin, ManufacturerCoreDTO
):
    pass


class ManufacturerUpdateDTO(BasePatchDTO):
    external_id: int | None = None
    brand: NonEmptyString | None = None
    logo_url: str | None = None
    country: Country | None = None
    is_archived: bool | None = None
