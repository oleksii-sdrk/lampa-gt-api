from dataclasses import dataclass, field

from pydantic import ValidationError

from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.country_slug import to_country_slug
from app.jobs.sync.catalog.schemas import (
    CatalogCarSpecDTO,
    MapParseError,
    RawCarDTO,
    RawCountryDTO,
    RawDescriptionDTO,
    RawTunerDTO,
)
from app.jobs.sync.catalog.urls import (
    GTUrlIdError,
    build_details_url,
    build_logo_url,
    build_thumbnail_url,
    parse_numeric_id,
)
from app.manufacturers.schemas import ManufacturerCreateDTO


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
