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
from app.track_layouts.enums import Bop, TimeAtStart


class TrackLayoutCoreDTO(BaseDTO):
    external_id: NonEmptyString
    name: NonEmptyString
    length_m: PositiveInt
    straight_m: PositiveFloat
    elevation_gap_m: NonNegativeFloat
    corner_count: PositiveInt
    bop: Bop | None = None
    pit_stop_s: PositiveInt | None = None
    has_rain: bool = False
    has_night: bool = False
    time_at_start_presets: list[TimeAtStart] = Field(default_factory=list)


class TrackLayoutBaseDTO(TrackLayoutCoreDTO):
    track_id: UUID


class TrackLayoutCreateDTO(TrackLayoutBaseDTO):
    pass


class TrackLayoutReadDTO(
    IDMixin, TimestampMixin, ArchivableMixin, TrackLayoutBaseDTO
):
    # None while the bucket has no map of the layout.
    thumbnail_url: NonEmptyString | None


class TrackLayoutPublicDTO(
    IDMixin, TimestampMixin, ArchivableMixin, TrackLayoutCoreDTO
):
    thumbnail_url: NonEmptyString | None


class TrackLayoutUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset({"bop", "pit_stop_s"})

    track_id: UUID | None = None
    external_id: NonEmptyString | None = None
    name: NonEmptyString | None = None
    length_m: PositiveInt | None = None
    straight_m: PositiveFloat | None = None
    elevation_gap_m: NonNegativeFloat | None = None
    corner_count: PositiveInt | None = None
    bop: Bop | None = None
    pit_stop_s: PositiveInt | None = None
    has_rain: bool | None = None
    has_night: bool | None = None
    time_at_start_presets: list[TimeAtStart] | None = None
    is_archived: bool | None = None
