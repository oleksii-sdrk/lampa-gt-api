from uuid import UUID

from pydantic import NonNegativeFloat, PositiveFloat, PositiveInt

from app.core.schemas.base import BaseDTO, IDMixin, NonBlankString, TimestampMixin


class TrackLayoutCoreDTO(BaseDTO):
    name: NonBlankString
    full_name: NonBlankString
    length_m: PositiveInt
    straight_m: PositiveFloat
    elevation_gap_m: NonNegativeFloat
    corner_count: PositiveInt


class TrackLayoutBaseDTO(TrackLayoutCoreDTO):
    external_id: NonBlankString
    track_id: UUID


class TrackLayoutCreateDTO(TrackLayoutBaseDTO):
    pass


class TrackLayoutReadDTO(IDMixin, TimestampMixin, TrackLayoutBaseDTO):
    pass


class TrackLayoutPublicDTO(IDMixin, TimestampMixin, TrackLayoutCoreDTO):
    pass


class TrackLayoutUpdateDTO(BaseDTO):
    track_id: UUID | None = None
    external_id: NonBlankString | None = None
    name: NonBlankString | None = None
    full_name: NonBlankString | None = None
    length_m: PositiveInt | None = None
    straight_m: PositiveFloat | None = None
    elevation_gap_m: NonNegativeFloat | None = None
    corner_count: PositiveInt | None = None
