from uuid import UUID

from pydantic import Field, NonNegativeFloat, PositiveFloat, PositiveInt

from app.core.schemas.base import (
    ArchivableMixin,
    BaseDTO,
    BasePatchDTO,
    IDMixin,
    NonEmptyString,
    TimestampMixin,
)
from app.track_layouts.enums import TimeAtStart


class TrackLayoutCoreDTO(BaseDTO):
    name: NonEmptyString
    full_name: NonEmptyString
    length_m: PositiveInt
    straight_m: PositiveFloat
    elevation_gap_m: NonNegativeFloat
    corner_count: PositiveInt
    has_rain: bool = False
    has_night: bool = False
    weather_slot_duration: int = 0
    time_at_start: list[TimeAtStart] = Field(default_factory=list)


class TrackLayoutBaseDTO(TrackLayoutCoreDTO):
    external_id: NonEmptyString
    track_id: UUID


class TrackLayoutCreateDTO(TrackLayoutBaseDTO):
    pass


class TrackLayoutReadDTO(IDMixin, TimestampMixin, ArchivableMixin, TrackLayoutBaseDTO):
    pass


class TrackLayoutPublicDTO(
    IDMixin, TimestampMixin, ArchivableMixin, TrackLayoutCoreDTO
):
    pass


class TrackLayoutUpdateDTO(BasePatchDTO):
    track_id: UUID | None = None
    external_id: NonEmptyString | None = None
    name: NonEmptyString | None = None
    full_name: NonEmptyString | None = None
    length_m: PositiveInt | None = None
    straight_m: PositiveFloat | None = None
    elevation_gap_m: NonNegativeFloat | None = None
    corner_count: PositiveInt | None = None
    has_rain: bool | None = None
    has_night: bool | None = None
    weather_slot_duration: int | None = None
    time_at_start: list[TimeAtStart] | None = None
    is_archived: bool | None = None
