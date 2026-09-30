import re
from dataclasses import dataclass

from app.cars.model import Aspiration, CarGroup, DriveTrain

_ASPIRATION_VALUES = {member.value for member in Aspiration}
_DRIVETRAIN_VALUES = {member.value for member in DriveTrain}
_CAR_GROUP_VALUES = {member.value for member in CarGroup}

_VALUE_WITH_UNIT_RE = re.compile(r"^(.+?)\s+(\S+)$")
_PP_RE = re.compile(r"^PP\s+([\d.,]+)$", re.IGNORECASE)
_DISPLACEMENT_RE = re.compile(r"^(.+?)\s+(cc)$")
_GROUP_CLASS_RE = re.compile(r"^Gr\.(.+)$")
_NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
_COMPOUND_NULL_A_RE = re.compile(r"^-\s*\S*(\s*/\s*-\s*\S*)?$")
_COMPOUND_NULL_B_RE = re.compile(r"\s/\s*-\s*\S*$")


class ParseSpecError(Exception):
    def __init__(self, field: str, raw: str, message: str | None = None):
        self.field = field
        self.raw = raw
        super().__init__(message or f"Failed to parse {field}: {raw!r}")


@dataclass
class DisplacementResult:
    engines: int
    displacement: int | None


def parse_null_sentinel(raw: str) -> bool:
    trimmed = raw.strip()
    return (
        trimmed == "-"
        or trimmed == "---"
        or trimmed.startswith("- ")
        or trimmed.startswith("--- ")
    )


def parse_compound_null_sentinel(raw: str) -> bool:
    if parse_null_sentinel(raw):
        return True

    trimmed = raw.strip()
    if _COMPOUND_NULL_A_RE.match(trimmed):
        return True

    return bool(_COMPOUND_NULL_B_RE.search(trimmed))


def _parse_locale_number(value: str, *, field: str, raw: str) -> float:
    number = value.strip().replace(",", "")
    if not _NUMBER_RE.fullmatch(number):
        raise ParseSpecError(field, raw, f"Invalid number: {value}")

    return float(number)


def _parse_locale_int(value: str, *, field: str, raw: str) -> int:
    parsed = _parse_locale_number(value, field=field, raw=raw)
    if not parsed.is_integer():
        raise ParseSpecError(field, raw, f"Expected a whole number, got: {value}")

    return int(parsed)


def _parse_value_with_unit(raw: str, *, field: str, unit: str) -> int | None:
    if parse_null_sentinel(raw):
        return None

    trimmed = raw.strip()
    match = _VALUE_WITH_UNIT_RE.match(trimmed)
    if not match:
        raise ParseSpecError(field, raw, f'Expected "<value> {unit}"')

    value_part, actual_unit = match.group(1), match.group(2)
    if actual_unit != unit:
        raise ParseSpecError(field, raw, f"Expected unit {unit}, got {actual_unit}")

    if "x" in value_part:
        raise ParseSpecError(field, raw, "Unexpected engine multiplier")

    return _parse_locale_int(value_part, field=field, raw=raw)


def parse_pp(raw: str) -> float | None:
    if parse_null_sentinel(raw):
        return None

    match = _PP_RE.match(raw.strip())
    if not match:
        raise ParseSpecError("pp", raw, 'Expected "PP <number>"')

    return _parse_locale_number(match.group(1), field="pp", raw=raw)


def parse_weight(raw: str) -> int | None:
    return _parse_value_with_unit(raw, field="weight", unit="kg")


def parse_length(raw: str) -> int | None:
    return _parse_value_with_unit(raw, field="length", unit="mm")


def parse_width(raw: str) -> int | None:
    return _parse_value_with_unit(raw, field="width", unit="mm")


def parse_height(raw: str) -> int | None:
    return _parse_value_with_unit(raw, field="height", unit="mm")


def parse_max_power(raw: str) -> str | None:
    if parse_compound_null_sentinel(raw):
        return None
    return raw.strip()


def parse_max_torque(raw: str) -> str | None:
    if parse_compound_null_sentinel(raw):
        return None
    return raw.strip()


def map_aspiration(raw: str) -> Aspiration | None:
    if parse_null_sentinel(raw):
        return None

    trimmed = raw.strip()
    if trimmed not in _ASPIRATION_VALUES:
        raise ParseSpecError("aspiration", raw, f"Unknown aspiration: {trimmed}")

    return Aspiration(trimmed)


def map_drivetrain(raw: str) -> DriveTrain | None:
    if parse_null_sentinel(raw):
        return None

    if raw not in _DRIVETRAIN_VALUES:
        raise ParseSpecError("drivetrain", raw, f"Unknown drivetrain: {raw}")

    return DriveTrain(raw)


def parse_group(car_class: str) -> CarGroup | None:
    """Lives here (not mapping.py, unlike JS's mapData.ts) so that
    app/sync/catalog/schemas.py can import all spec parsers from one place
    without importing mapping.py -- avoids a schemas<->mapping import cycle."""
    if parse_null_sentinel(car_class):
        return None

    match = _GROUP_CLASS_RE.match(car_class)
    raw_group = match.group(1) if match else None
    if not raw_group:
        raise ParseSpecError("group", car_class, f"Invalid car class: {car_class}")

    if raw_group not in _CAR_GROUP_VALUES:
        raise ParseSpecError("group", car_class, f"Unsupported car group: {car_class}")

    return CarGroup(raw_group)


def parse_displacement(raw: str) -> DisplacementResult:
    if parse_null_sentinel(raw):
        return DisplacementResult(engines=1, displacement=None)

    trimmed = raw.strip()
    match = _DISPLACEMENT_RE.match(trimmed)
    if not match:
        raise ParseSpecError("displacement", raw, 'Expected "<value> cc"')

    value_part = match.group(1)
    engine_parts = value_part.split("x")

    if len(engine_parts) == 1:
        return DisplacementResult(
            engines=1,
            displacement=_parse_locale_int(
                engine_parts[0], field="displacement", raw=raw
            ),
        )

    if len(engine_parts) == 2:
        displacement = _parse_locale_int(engine_parts[0], field="displacement", raw=raw)
        try:
            engines = int(engine_parts[1])
        except ValueError as err:
            raise ParseSpecError(
                "displacement", raw, f"Invalid engine count: {engine_parts[1]}"
            ) from err

        if engines < 1:
            raise ParseSpecError(
                "displacement", raw, f"Invalid engine count: {engine_parts[1]}"
            )

        return DisplacementResult(engines=engines, displacement=displacement)

    raise ParseSpecError("displacement", raw, 'Expected "<cc>" or "<cc>x<engines>"')
