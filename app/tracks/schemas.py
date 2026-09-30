from app.core.schemas.base import BaseDTO, IDMixin, NonBlankString, TimestampMixin


class TrackCoreDTO(BaseDTO):
    name: NonBlankString
    country: NonBlankString
    thumbnail_url: NonBlankString


class TrackBaseDTO(TrackCoreDTO):
    external_id: NonBlankString


class TrackCreateDTO(TrackBaseDTO):
    pass


class TrackReadDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    pass


class TrackPublicDTO(IDMixin, TimestampMixin, TrackCoreDTO):
    pass


class TrackUpdateDTO(BaseDTO):
    external_id: NonBlankString | None = None
    name: NonBlankString | None = None
    country: NonBlankString | None = None
    thumbnail_url: NonBlankString | None = None
