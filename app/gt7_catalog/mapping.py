import re
from collections.abc import Mapping

from pydantic import ValidationError

from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.exceptions import UpstreamError
from app.gt7_catalog.schemas import (
    Gt7CarDTO,
    Gt7ManufacturerDTO,
    RawCarDTO,
    RawTunerDTO,
)
from app.jobs.upstream import summarize_validation_error
from app.manufacturers.enums import Country

# The site's own codes, the same in every locale.
_ASPIRATIONS: Mapping[int, Aspiration | None] = {
    0: Aspiration.NA,
    1: Aspiration.TC,
    2: Aspiration.SC,
    3: Aspiration.TC_SC,
    4: Aspiration.EV,
    5: None,
}
_COUNTRIES: Mapping[str, Country | None] = {
    "carctry0": None,  # "Others"
    "carctry2": Country.JP,
    "carctry3": Country.US,
    "carctry4": Country.GB,
    "carctry5": Country.DE,
    "carctry6": Country.FR,
    "carctry7": Country.IT,
    "carctry9": Country.KR,
    "carctry12": Country.SE,
    "carctry15": Country.AT,
    "carctry19": Country.CZ,
    "carctry20": Country.CN,
}
# Classes that are not a group: road cars (N) and everything else (X).
_NON_GROUP_CLASSES = {"N", "X"}
_UNKNOWN = -1
_MAX_REPORTED_ERRORS = 20

_ID_RE = re.compile(r"^(?:car|tnr)(\d+)$")
# "Гр. N" in ru, "Gr.N" in gb: the class is the last token.
_CLASS_RE = re.compile(r"([0-9A-Z]+)$")
_PP_RE = re.compile(r"(\d+(?:\.\d+)?)$")
# "210 л. с. / 6 500 об/мин"; "-" instead of a number when it is unknown.
_RPM_RE = re.compile(r"/\s*(-|\d[\d\s]*)\s*\D*$")
_DISPLACEMENT_RE = re.compile(r"^(\d+)(?:x(\d+))?$")
_VGT_RE = re.compile(r"\bVGT\b")


class _MappingError(ValueError):
    pass


def _parse_id(value: str) -> int:
    match = _ID_RE.match(value)

    if match is None:
        raise _MappingError(f"unexpected id {value!r}")

    return int(match.group(1))


def _known_int(value: float) -> int | None:
    if value == _UNKNOWN:
        return None

    if not value.is_integer():
        raise _MappingError(f"expected a whole number, got {value}")

    return int(value)


def _known_float(value: float) -> float | None:
    return None if value == _UNKNOWN else value


def _parse_rpm(value: str) -> int | None:
    match = _RPM_RE.search(value)

    if match is None:
        raise _MappingError(f"no rpm in {value!r}")

    digits = match.group(1)
    return None if digits == "-" else int(re.sub(r"\s", "", digits))


def _parse_group(car_class: str) -> CarGroup | None:
    match = _CLASS_RE.search(car_class)

    if match is None:
        raise _MappingError(f"unexpected class {car_class!r}")

    value = match.group(1)

    if value in _NON_GROUP_CLASSES:
        return None

    try:
        return CarGroup(value)
    except ValueError as err:
        raise _MappingError(f"unknown class {car_class!r}") from err


def _parse_pp(value: str) -> float:
    match = _PP_RE.search(value)

    if match is None:
        raise _MappingError(f"unexpected PP {value!r}")

    return float(match.group(1))


def _parse_displacement(value: str) -> tuple[int | None, int]:
    """The displacement of one engine, and how many engines there are."""
    if value == str(_UNKNOWN):
        return None, 1

    match = _DISPLACEMENT_RE.match(value)

    if match is None:
        raise _MappingError(f"unexpected displacement {value!r}")

    return int(match.group(1)), int(match.group(2) or 1)


def _parse_drivetrain(value: str) -> DriveTrain | None:
    if value.strip("-") == "":
        return None

    try:
        return DriveTrain(value)
    except ValueError as err:
        raise _MappingError(f"unknown drivetrain {value!r}") from err


def _parse_aspiration(value: int) -> Aspiration | None:
    if value not in _ASPIRATIONS:
        raise _MappingError(f"unknown aspiration code {value}")

    return _ASPIRATIONS[value]


def _is_vgt(car: RawCarDTO) -> bool:
    return bool(_VGT_RE.search(car.name_short)) or (
        "Vision Gran Turismo" in car.name_long
    )


def _map_car(car: RawCarDTO) -> Gt7CarDTO:
    displacement, engines = _parse_displacement(car.displacement)
    hp_power = _known_int(car.power)
    max_torque = _known_float(car.torque)

    return Gt7CarDTO(
        external_id=_parse_id(car.id),
        manufacturer_external_id=_parse_id(car.manufacturer_id),
        model=car.name_short,
        pp=_parse_pp(car.performance_point),
        group=_parse_group(car.car_class),
        is_vgt=_is_vgt(car),
        drivetrain=_parse_drivetrain(car.drive_train),
        aspiration=_parse_aspiration(car.aspiration),
        displacement=displacement,
        engines=engines,
        hp_power=hp_power,
        # An rpm without its value would break the database's rule.
        hp_power_rpm=_parse_rpm(car.max_power)
        if hp_power is not None
        else None,
        max_torque=max_torque,
        max_torque_rpm=(
            _parse_rpm(car.max_torque) if max_torque is not None else None
        ),
        weight=_known_int(car.weight),
        length=_known_int(car.length),
        width=_known_int(car.width),
        height=_known_int(car.height),
    )


def _raise_if_any(errors: list[str], what: str) -> None:
    if not errors:
        return

    shown = errors[:_MAX_REPORTED_ERRORS]
    more = len(errors) - len(shown)
    suffix = f" (+{more} more)" if more else ""
    raise UpstreamError(f"Unexpected GT7 {what}: {'; '.join(shown)}{suffix}")


def map_cars(cars: Mapping[str, RawCarDTO]) -> list[Gt7CarDTO]:
    """Every car or none: one the mapping does not understand means the site
    changed, which is for a developer to look at, not to be guessed around."""
    mapped: list[Gt7CarDTO] = []
    errors: list[str] = []

    for key, car in cars.items():
        try:
            mapped.append(_map_car(car))
        except _MappingError as err:
            errors.append(f"{key}: {err}")
        except ValidationError as err:
            errors.append(f"{key}: {summarize_validation_error(err)}")

    _raise_if_any(errors, "cars")
    return mapped


def map_manufacturers(
    tuners: Mapping[str, RawTunerDTO],
    cars: Mapping[str, RawCarDTO],
) -> list[Gt7ManufacturerDTO]:
    """GT7 gives a manufacturer no country of its own; its cars carry one.
    A manufacturer whose cars disagree, or that has none, gets no country."""
    country_ids: dict[str, set[str]] = {}

    for car in cars.values():
        country_ids.setdefault(car.manufacturer_id, set()).add(car.country_id)

    mapped: list[Gt7ManufacturerDTO] = []
    errors: list[str] = []

    for key, tuner in tuners.items():
        ids = country_ids.get(tuner.id, set())
        country_id = next(iter(ids)) if len(ids) == 1 else None

        try:
            if country_id is not None and country_id not in _COUNTRIES:
                raise _MappingError(f"unknown country id {country_id!r}")

            mapped.append(
                Gt7ManufacturerDTO(
                    external_id=_parse_id(tuner.id),
                    brand=tuner.name,
                    country=_COUNTRIES.get(country_id) if country_id else None,
                )
            )
        except _MappingError as err:
            errors.append(f"{key}: {err}")
        except ValidationError as err:
            errors.append(f"{key}: {summarize_validation_error(err)}")

    _raise_if_any(errors, "manufacturers")
    return mapped
