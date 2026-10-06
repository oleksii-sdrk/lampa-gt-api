from app.core.schemas.base import (
    ArchivableMixin,
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)


class TrackCoreDTO(BaseDTO):
    name: NonEmptyString
    country: NonEmptyString
    thumbnail_url: NonEmptyString


class TrackBaseDTO(TrackCoreDTO):
    external_id: NonEmptyString


class TrackCreateDTO(TrackBaseDTO):
    pass


class TrackReadDTO(IDMixin, TimestampMixin, ArchivableMixin, TrackBaseDTO):
    pass


class TrackPublicDTO(IDMixin, TimestampMixin, ArchivableMixin, TrackCoreDTO):
    pass


class TrackUpdateDTO(BasePatchDTO):
    external_id: NonEmptyString | None = None
    name: NonEmptyString | None = None
    country: NonEmptyString | None = None
    thumbnail_url: NonEmptyString | None = None
    is_archived: bool | None = None
