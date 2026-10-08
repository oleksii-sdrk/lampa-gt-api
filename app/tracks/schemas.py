from app.core.schemas.base import (
    ArchivableMixin,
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


class TrackReadDTO(IDMixin, TimestampMixin, ArchivableMixin, TrackBaseDTO):
    pass


class TrackPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, TrackBaseDTO):
    pass


class TrackUpdateDTO(BasePatchDTO):
    name: NonEmptyString | None = None
    country: NonEmptyString | None = None
    thumbnail_url: NonEmptyString | None = None
    is_archived: bool | None = None
