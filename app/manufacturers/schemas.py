from app.core.schemas.base import BaseDTO, IDMixin, NonEmptyString, TimestampMixin


class ManufacturerCoreDTO(BaseDTO):
    brand: NonEmptyString
    logo_url: str


class ManufacturerBaseDTO(ManufacturerCoreDTO):
    external_id: int


class ManufacturerCreateDTO(ManufacturerBaseDTO):
    pass


class ManufacturerReadDTO(IDMixin, TimestampMixin, ManufacturerBaseDTO):
    pass


class ManufacturerPublicDTO(IDMixin, TimestampMixin, ManufacturerCoreDTO):
    pass


class ManufacturerUpdateDTO(BaseDTO):
    external_id: int | None = None
    brand: NonEmptyString | None = None
    logo_url: str | None = None
