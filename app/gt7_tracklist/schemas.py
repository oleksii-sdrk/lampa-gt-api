from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeFloat,
    PositiveFloat,
    PositiveInt,
)

from app.core.schemas.base import NonEmptyString
from app.tracks.enums import TrackCountry

# --- Raw wire shapes ---------------------------------------------------
# Only the fields the mapping reads. Numbers come from the `*_v` fields,
# which do not depend on the locale's formatting.


class RawTrackLayoutDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    base_id: str = Field(alias="baseId")
    name_base: str = Field(alias="nameBase")
    name_long: str = Field(alias="nameLong")
    country_name: str = Field(alias="countryName")
    length: float = Field(alias="length_v")
    straight: float = Field(alias="straight_v")
    elevation_gap: float = Field(alias="elevationGap_v")
    corner_count: int = Field(alias="cornerCount")


class RawTracklistDTO(BaseModel):
    # The same layouts twice, keyed by their id: once for the numbers, once
    # for the names.
    metric: dict[str, RawTrackLayoutDTO]
    english: dict[str, RawTrackLayoutDTO]
    # The chunk that names a track's logo, by the track's id.
    logo_chunk_urls: dict[str, str]


# --- Mapped shapes -----------------------------------------------------
# What GT7 says about a track or a layout, in the database's terms. Only the
# fields GT7 owns: BoP, pit stop, weather and the rest are the admin's.


class Gt7TrackDTO(BaseModel):
    external_id: NonEmptyString
    name: NonEmptyString
    # None for a country TrackCountry does not have yet.
    country: TrackCountry | None


class Gt7TrackLayoutDTO(BaseModel):
    external_id: NonEmptyString
    track_external_id: NonEmptyString
    # A suggestion: stored layouts have names of their own.
    name: NonEmptyString
    length_m: PositiveInt
    straight_m: PositiveFloat
    elevation_gap_m: NonNegativeFloat
    corner_count: PositiveInt
