from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveFloat,
    PositiveInt,
    ValidationInfo,
    field_validator,
    model_validator,
)

from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.schemas.base import NonBlankString, NonEmptyString
from app.jobs.sync.catalog.spec_parse import (
    ParseSpecError,
    map_aspiration,
    map_drivetrain,
    parse_displacement,
    parse_group,
    parse_height,
    parse_length,
    parse_max_power,
    parse_max_torque,
    parse_pp,
    parse_weight,
    parse_width,
)
from app.jobs.sync.catalog.urls import GTUrlIdError, parse_numeric_id
from app.track_layouts.schemas import TrackLayoutCoreDTO

# --- Raw wire shapes -------------------------------------------------------
# GT7 never validated these at all (catalog chunks are eval'd JS, no runtime
# check on shape) -- this is new correctness coverage the JS version lacked.


class RawCarDTO(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: str
    manufacturer_id: str = Field(alias="manufacturerId")
    country_id: str = Field(alias="countryId")
    name_short: str = Field(alias="nameShort")
    car_class: str = Field(alias="carClass")
    performance_point: str = Field(alias="performancePoint")
    displacement: str
    drive_train: str = Field(alias="driveTrain")
    max_power: str = Field(alias="maxPower")
    max_torque: str = Field(alias="maxTorque")
    aspiration_long: str = Field(alias="aspirationLong")
    weight: str
    length: str
    width: str
    height: str


class RawTunerDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str


class RawDescriptionDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    hero: str
    desc: str


class RawCountryDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str


class RawTrackMetricDTO(BaseModel):
    """A record of the de tracks chunk -- only the numbers, which are metric
    there (the gb chunk has them in miles). Strict on purpose: a value that is
    missing, non-numeric or out of range means the chunk changed shape."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: NonBlankString
    base_id: NonBlankString = Field(alias="baseId")
    corner_count: PositiveInt = Field(alias="cornerCount")
    length_m: PositiveInt = Field(alias="length_v")
    straight_m: PositiveFloat = Field(alias="straight_v")
    # Flat tracks really report 0.
    elevation_gap_m: NonNegativeFloat = Field(alias="elevationGap_v")


class RawTrackNamesDTO(BaseModel):
    """A record of the gb tracks chunk -- only the text (English)."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: NonBlankString
    base_id: NonBlankString = Field(alias="baseId")
    name_base: NonBlankString = Field(alias="nameBase")
    name_long: NonBlankString = Field(alias="nameLong")
    country_name: NonBlankString = Field(alias="countryName")


# --- Mapping-stage shapes ---------------------------------------------------


class MapParseError(BaseModel):
    model_config = ConfigDict(frozen=True)

    car_id: str
    field: str
    raw: str
    message: str


def _record_lenient_error(info: ValidationInfo, err: ParseSpecError) -> None:
    if info.context is None:
        return

    errors: list[MapParseError] | None = info.context.get("parse_errors")
    if errors is None:
        return

    errors.append(
        MapParseError(
            car_id=info.context.get("car_id", ""),
            field=err.field,
            raw=err.raw,
            message=str(err),
        )
    )


class CatalogCarSpecDTO(BaseModel):
    """Field-by-field strictness mirrors DB nullability (see cars/model.py):
    fields with no viable fallback are strict (a parse failure raises a
    ValidationError, and mapping.map_cars rejects the whole car row);
    fields the DB models as nullable degrade gracefully to None plus a
    recorded parse error, matching the pre-port JS behaviour exactly.

    Deliberately does NOT subclass app.cars.schemas.CarCoreDTO -- keeps
    app/cars/ from ever needing to import sync-specific parsers. The sync
    service turns a validated instance into a CarCreateDTO once the
    manufacturer's UUID is known."""

    model_config = ConfigDict(extra="ignore")

    # Strict: no viable DB fallback, a parse failure rejects the whole car.
    external_id: PositiveInt
    manufacturer_external_id: PositiveInt
    model: NonEmptyString
    thumbnail_url: NonEmptyString
    details_url: NonEmptyString
    country: NonEmptyString
    tagline: str
    description: NonEmptyString

    # Lenient: nullable in the DB, a parse failure degrades to None.
    pp: NonNegativeFloat | None = None
    displacement: NonNegativeInt | None = None
    engines: PositiveInt = 1
    max_power: NonEmptyString | None = None
    max_torque: NonEmptyString | None = None
    group: CarGroup | None = None
    drivetrain: DriveTrain | None = None
    aspiration: Aspiration | None = None
    weight: NonNegativeInt | None = None
    length: NonNegativeInt | None = None
    width: NonNegativeInt | None = None
    height: NonNegativeInt | None = None

    @field_validator("external_id", "manufacturer_external_id", mode="before")
    @classmethod
    def _parse_id(cls, raw: str, info: ValidationInfo) -> int:
        prefix = "car" if info.field_name == "external_id" else "tnr"
        try:
            return parse_numeric_id(raw, prefix)  # type: ignore[arg-type]
        except GTUrlIdError as err:
            raise ValueError(str(err)) from err

    @field_validator("pp", mode="before")
    @classmethod
    def _parse_pp(cls, raw: str, info: ValidationInfo) -> float | None:
        try:
            return parse_pp(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("max_power", mode="before")
    @classmethod
    def _parse_max_power(cls, raw: str, info: ValidationInfo) -> str | None:
        try:
            return parse_max_power(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("max_torque", mode="before")
    @classmethod
    def _parse_max_torque(cls, raw: str, info: ValidationInfo) -> str | None:
        try:
            return parse_max_torque(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("group", mode="before")
    @classmethod
    def _parse_car_group(cls, raw: str, info: ValidationInfo) -> CarGroup | None:
        try:
            return parse_group(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("drivetrain", mode="before")
    @classmethod
    def _parse_drivetrain(cls, raw: str, info: ValidationInfo) -> DriveTrain | None:
        try:
            return map_drivetrain(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("aspiration", mode="before")
    @classmethod
    def _parse_aspiration(cls, raw: str, info: ValidationInfo) -> Aspiration | None:
        try:
            return map_aspiration(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("weight", mode="before")
    @classmethod
    def _parse_weight(cls, raw: str, info: ValidationInfo) -> int | None:
        try:
            return parse_weight(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("length", mode="before")
    @classmethod
    def _parse_length(cls, raw: str, info: ValidationInfo) -> int | None:
        try:
            return parse_length(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("width", mode="before")
    @classmethod
    def _parse_width(cls, raw: str, info: ValidationInfo) -> int | None:
        try:
            return parse_width(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @field_validator("height", mode="before")
    @classmethod
    def _parse_height(cls, raw: str, info: ValidationInfo) -> int | None:
        try:
            return parse_height(raw)
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            return None

    @model_validator(mode="before")
    @classmethod
    def _parse_displacement_and_engines(cls, data: dict, info: ValidationInfo) -> dict:
        # engines/displacement come from ONE raw string (parseDisplacement in
        # JS returns both together) -- handled here, not as two independent
        # field_validators, so a bad string can't reject the whole car just
        # because "engines" would otherwise be treated as strict. Both stay
        # lenient with JS's exact fallback: engines=1, displacement=None.
        raw = data.get("displacement")
        if not isinstance(raw, str):
            return data

        try:
            result = parse_displacement(raw)
            data["displacement"] = result.displacement
            data["engines"] = result.engines
        except ParseSpecError as err:
            _record_lenient_error(info, err)
            data["displacement"] = None
            data["engines"] = 1

        return data


class CatalogTrackLayoutDTO(TrackLayoutCoreDTO):
    """A layout ready to be stored, except for the parent track's UUID, which
    is only known once the tracks are upserted (same idea as
    CatalogCarSpecDTO)."""

    external_id: NonBlankString
    track_external_id: NonBlankString


class CatalogSyncStatsDTO(BaseModel):
    locale: str
    brands_upserted: int
    cars_upserted: int
    car_ids_seen: int
    unknown_country_count: int
    missing_car_ids: list[str]
    rejected_car_ids: list[str]
    missing_country_ids: list[str]
    parse_errors: list[MapParseError]
    tracks_upserted: int
    layouts_upserted: int
    # Layouts whose name couldn't be split off the track name and so is the
    # full `nameLong` -- worth fixing by hand (or by a naming override).
    partially_parsed_layout_ids: list[str]
