from app.core.schemas.base import BaseDTO, IDMixin, NonEmptyString, TimestampMixin


class TrackCoreDTO(BaseDTO):
    name: NonEmptyString
    country: NonEmptyString
    thumbnail_url: NonEmptyString


class TrackBaseDTO(TrackCoreDTO):
    external_id: NonEmptyString


class TrackCreateDTO(TrackBaseDTO):
    pass


class TrackReadDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    pass


class TrackPublicDTO(IDMixin, TimestampMixin, TrackCoreDTO):
    pass


class TrackUpdateDTO(BaseDTO):
    external_id: NonEmptyString | None = None
    name: NonEmptyString | None = None
    country: NonEmptyString | None = None
    thumbnail_url: NonEmptyString | None = None
