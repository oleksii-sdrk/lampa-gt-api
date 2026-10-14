from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)


class TrackBaseDTO(BaseDTO):
    name: NonEmptyString
    country: NonEmptyString
    thumbnail_url: NonEmptyString


class TrackCreateDTO(TrackBaseDTO):
    pass


class TrackReadDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    pass


class TrackPublicDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    pass


class TrackUpdateDTO(BasePatchDTO):
    name: NonEmptyString | None = None
    country: NonEmptyString | None = None
    thumbnail_url: NonEmptyString | None = None
