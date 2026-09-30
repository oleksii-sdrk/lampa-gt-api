from dataclasses import dataclass, field

from pydantic import ValidationError

from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.country_slug import to_country_slug
from app.jobs.sync.catalog.schemas import (
    CatalogCarSpecDTO,
    CatalogTrackLayoutDTO,
    MapParseError,
    RawCarDTO,
    RawCountryDTO,
    RawDescriptionDTO,
    RawTrackMetricDTO,
    RawTrackNamesDTO,
    RawTunerDTO,
)
from app.jobs.sync.catalog.track_country_slug import (
    UnknownTrackCountryError,
    to_track_country_slug,
)
from app.jobs.sync.catalog.track_naming import derive_layout_name, derive_track_name
from app.jobs.sync.catalog.urls import (
    GTUrlIdError,
    build_details_url,
    build_logo_url,
    build_thumbnail_url,
    parse_numeric_id,
)
from app.jobs.upstream import summarize_validation_error
from app.manufacturers.schemas import ManufacturerCreateDTO
from app.tracks.schemas import TrackCreateDTO

_MAX_REPORTED_TRACK_ERRORS = 20


@dataclass
class MapCarsResult:
    cars: list[CatalogCarSpecDTO]
    missing_ids: list[str]
    rejected_car_ids: list[str] = field(default_factory=list)
    missing_country_ids: list[str] = field(default_factory=list)
    # Cars whose countryId had no matching entry in countries_by_id, so their
    # country fell back to "jp". Fixes JS's dead unknownCountryCount stat
    # (which counted country === 'unknown', a value toCountrySlug never
    # actually produces -- it was always 0).
    unknown_country_count: int = 0
    parse_errors: list[MapParseError] = field(default_factory=list)


def map_brands(tuners_by_id: dict[str, RawTunerDTO]) -> list[ManufacturerCreateDTO]:
    brands: list[ManufacturerCreateDTO] = []

    for tuner in tuners_by_id.values():
        try:
            brands.append(
                ManufacturerCreateDTO(
                    external_id=parse_numeric_id(tuner.id, "tnr"),
                    brand=tuner.name.strip(),
                    logo_url=build_logo_url(tuner.id),
                )
            )
        except (GTUrlIdError, ValidationError) as err:
            raise UpstreamError(
                f"Invalid tuner {tuner.id!r} in catalog: {err}"
            ) from err

    brands.sort(key=lambda brand: brand.external_id)
    return brands


def map_cars(
    *,
    locale: str,
    car_id_list: list[str],
    cars_by_id: dict[str, RawCarDTO],
    countries_by_id: dict[str, RawCountryDTO],
    descriptions_by_id: dict[str, RawDescriptionDTO],
) -> MapCarsResult:
    missing_ids: list[str] = []
    rejected_car_ids: list[str] = []
    missing_country_ids: set[str] = set()
    unknown_country_count = 0
    parse_errors: list[MapParseError] = []
    cars: list[CatalogCarSpecDTO] = []

    for car_id in car_id_list:
        car = cars_by_id.get(car_id)
        if car is None:
            missing_ids.append(car_id)
            continue

        details = descriptions_by_id.get(car_id)
        country = countries_by_id.get(car.country_id)
        if country is None:
            missing_country_ids.add(car.country_id)
            unknown_country_count += 1

        raw = {
            "external_id": car.id,
            "manufacturer_external_id": car.manufacturer_id,
            "model": car.name_short,
            "thumbnail_url": build_thumbnail_url(car.id),
            "details_url": build_details_url(locale, car.id),
            "country": to_country_slug(country.name if country else None),
            "tagline": details.hero if details else "",
            "description": details.desc if details else "",
            "pp": car.performance_point,
            "displacement": car.displacement,
            "max_power": car.max_power,
            "max_torque": car.max_torque,
            "group": car.car_class,
            "drivetrain": car.drive_train,
            "aspiration": car.aspiration_long,
            "weight": car.weight,
            "length": car.length,
            "width": car.width,
            "height": car.height,
        }

        try:
            spec = CatalogCarSpecDTO.model_validate(
                raw, context={"parse_errors": parse_errors, "car_id": car.id}
            )
        except ValidationError as err:
            rejected_car_ids.append(car_id)
            for error in err.errors():
                parse_errors.append(
                    MapParseError(
                        car_id=car_id,
                        field=".".join(str(part) for part in error["loc"]) or "unknown",
                        raw=str(error.get("input", "")),
                        message=error["msg"],
                    )
                )
            continue

        cars.append(spec)

    return MapCarsResult(
        cars=cars,
        missing_ids=missing_ids,
        rejected_car_ids=rejected_car_ids,
        missing_country_ids=sorted(missing_country_ids),
        unknown_country_count=unknown_country_count,
        parse_errors=parse_errors,
    )


@dataclass
class MapTracksResult:
    tracks: list[TrackCreateDTO]
    layouts: list[CatalogTrackLayoutDTO]
    partially_parsed_layout_ids: list[str]


def _describe_id_mismatch(label: str, ids: set[str]) -> str:
    return f"{label}: {', '.join(sorted(ids))}"


def map_tracks(
    *,
    track_id_list: list[str],
    metrics_by_id: dict[str, RawTrackMetricDTO],
    names_by_id: dict[str, RawTrackNamesDTO],
    thumbnail_urls_by_base_id: dict[str, str],
) -> MapTracksResult:
    """Unlike map_cars, nothing is skipped or degraded to a fallback: any
    inconsistency in the tracklist data raises, so a broken parser shows up in
    the logs instead of as quietly wrong rows."""
    errors: list[str] = []

    listed = set(track_id_list)
    if len(listed) != len(track_id_list):
        errors.append("duplicate ids in the track id list")
    for label, ids in (
        ("in id list but not in the de chunk", listed - metrics_by_id.keys()),
        ("in id list but not in the gb chunk", listed - names_by_id.keys()),
        ("in the de chunk but not in id list", metrics_by_id.keys() - listed),
        ("in the gb chunk but not in id list", names_by_id.keys() - listed),
    ):
        if ids:
            errors.append(_describe_id_mismatch(label, set(ids)))
    if errors:
        raise UpstreamError(f"Invalid tracklist catalog: {'; '.join(errors)}")

    names_by_base_id: dict[str, list[RawTrackNamesDTO]] = {}
    for track_id in track_id_list:
        metric, names = metrics_by_id[track_id], names_by_id[track_id]
        if metric.base_id != names.base_id:
            errors.append(
                f"{track_id}: baseId differs between chunks "
                f"({metric.base_id!r} vs {names.base_id!r})"
            )
            continue
        names_by_base_id.setdefault(names.base_id, []).append(names)

    tracks: list[TrackCreateDTO] = []
    track_name_by_base_id: dict[str, str] = {}
    for base_id, group in names_by_base_id.items():
        if (
            len({n.name_base for n in group}) > 1
            or len({n.country_name for n in group}) > 1
        ):
            errors.append(f"{base_id}: layouts disagree on nameBase or countryName")
            continue

        thumbnail_url = thumbnail_urls_by_base_id.get(base_id)
        if thumbnail_url is None:
            errors.append(f"{base_id}: no thumbnail in the site bundle")
            continue

        try:
            track_name = derive_track_name(base_id, group[0].name_base)
            tracks.append(
                TrackCreateDTO(
                    external_id=base_id,
                    name=track_name,
                    country=to_track_country_slug(group[0].country_name),
                    thumbnail_url=thumbnail_url,
                )
            )
            track_name_by_base_id[base_id] = track_name
        except UnknownTrackCountryError as err:
            errors.append(f"{base_id}: {err}")
        except ValidationError as err:
            errors.append(f"{base_id}: {summarize_validation_error(err)}")

    layouts: list[CatalogTrackLayoutDTO] = []
    partially_parsed_layout_ids: list[str] = []
    for track_id in track_id_list:
        metric, names = metrics_by_id[track_id], names_by_id[track_id]
        parent_name = track_name_by_base_id.get(names.base_id)
        if parent_name is None:
            continue  # its track already failed above

        layout_name = derive_layout_name(
            base_id=names.base_id, track_name=parent_name, name_long=names.name_long
        )
        if not layout_name.fully_parsed:
            partially_parsed_layout_ids.append(track_id)

        try:
            layouts.append(
                CatalogTrackLayoutDTO(
                    external_id=track_id,
                    track_external_id=names.base_id,
                    name=layout_name.name,
                    full_name=names.name_long,
                    length_m=metric.length_m,
                    straight_m=metric.straight_m,
                    elevation_gap_m=metric.elevation_gap_m,
                    corner_count=metric.corner_count,
                )
            )
        except ValidationError as err:
            errors.append(f"{track_id}: {summarize_validation_error(err)}")

    if errors:
        shown = errors[:_MAX_REPORTED_TRACK_ERRORS]
        more = len(errors) - len(shown)
        suffix = f" (+{more} more)" if more else ""
        raise UpstreamError(f"Invalid tracklist catalog: {'; '.join(shown)}{suffix}")

    return MapTracksResult(
        tracks=tracks,
        layouts=layouts,
        partially_parsed_layout_ids=partially_parsed_layout_ids,
    )
