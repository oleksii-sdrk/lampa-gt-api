from app.core.schemas.base import (
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)
from app.tracks.enums import TrackCountry


class TrackBaseDTO(BaseDTO):
    external_id: NonEmptyString
    name: NonEmptyString
    country: TrackCountry


class TrackCreateDTO(TrackBaseDTO):
    pass


class TrackReadDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    # None while the bucket has no logo of the track.
    logo_url: NonEmptyString | None


class TrackPublicDTO(IDMixin, TimestampMixin, TrackBaseDTO):
    logo_url: NonEmptyString | None


class TrackUpdateDTO(BasePatchDTO):
    external_id: NonEmptyString | None = None
    name: NonEmptyString | None = None
    country: TrackCountry | None = None
