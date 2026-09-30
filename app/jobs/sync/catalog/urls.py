from typing import Literal

from app.jobs.sync.catalog.config import GT7_BASE_URL


class GTUrlIdError(ValueError):
    """Subclasses ValueError so it can be raised directly from a pydantic
    field_validator and turn into a normal ValidationError."""


def parse_numeric_id(value: str, prefix: Literal["car", "tnr"]) -> int:
    if not value.startswith(prefix):
        raise GTUrlIdError(f"Expected {prefix} id, got: {value}")

    numeric_part = value[len(prefix) :]

    try:
        parsed = int(numeric_part)
    except ValueError as err:
        raise GTUrlIdError(f"Invalid numeric id: {value}") from err

    if parsed < 0:
        raise GTUrlIdError(f"Invalid numeric id: {value}")

    return parsed


def build_details_url(locale: str, car_id: str) -> str:
    return f"{GT7_BASE_URL}/{locale}/gt7/carlist/id/{car_id}"


def build_thumbnail_url(car_id: str) -> str:
    return f"{GT7_BASE_URL}/common/dist/gt7/carlist/car_thumbnails/{car_id}.png"


def build_logo_url(tuner_id: str) -> str:
    return f"{GT7_BASE_URL}/common/dist/gt7/carlist/tuner_logos/light/{tuner_id}.png"
