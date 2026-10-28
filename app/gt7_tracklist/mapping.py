import re
from collections import Counter
from collections.abc import Mapping

from pydantic import ValidationError

from app.core.exceptions import UpstreamError
from app.gt7_tracklist.schemas import (
    Gt7TrackDTO,
    Gt7TrackLayoutDTO,
    RawTrackLayoutDTO,
    RawTracklistDTO,
)
from app.jobs.upstream import summarize_validation_error
from app.tracks.enums import TrackCountry

# As gb names them; one that is not here leaves the country to the admin.
_COUNTRIES: Mapping[str, TrackCountry] = {
    "Australia": TrackCountry.AU,
    "Austria": TrackCountry.AT,
    "Belgium": TrackCountry.BE,
    "Brazil": TrackCountry.BR,
    "Canada": TrackCountry.CA,
    "Croatia": TrackCountry.HR,
    "France": TrackCountry.FR,
    "Germany": TrackCountry.DE,
    "Italy": TrackCountry.IT,
    "Japan": TrackCountry.JP,
    "Spain": TrackCountry.ES,
    "Switzerland": TrackCountry.CH,
    "UAE": TrackCountry.AE,
    "United Kingdom": TrackCountry.GB,
    "United States": TrackCountry.US,
}
# What the stored layouts are called when a track has only the one.
_SOLE_LAYOUT_NAME = "Full Course"
_MAX_REPORTED_ERRORS = 20

_ID_RE = re.compile(r"^[0-9a-f]{6}$")
# "Willow Springs International Raceway: Big Willow", "Alsace - Village".
_NAME_SEPARATOR_RE = re.compile(r"^[\s:\-–]+")


class _MappingError(ValueError):
    pass


def _parse_id(value: str) -> str:
    if _ID_RE.match(value) is None:
        raise _MappingError(f"unexpected id {value!r}")

    return value


def _whole(value: float) -> int:
    if not value.is_integer():
        raise _MappingError(f"expected a whole number, got {value}")

    return int(value)


def _layout_name(raw: RawTrackLayoutDTO, *, is_sole: bool) -> str:
    """The layout's own part of GT7's long name, as the stored layouts are
    named: "Alsace - Village" is "Village", "Trial Mountain Circuit Reverse"
    is "Full Course Reverse", and the only layout of a track is "Full
    Course". A long name that does not start with the track's is kept whole
    ("BB Raceway Reverse")."""
    if is_sole:
        return _SOLE_LAYOUT_NAME

    track_name = raw.name_base.strip()
    long_name = raw.name_long.strip()

    if not long_name.startswith(track_name):
        return long_name

    own = _NAME_SEPARATOR_RE.sub("", long_name[len(track_name) :]).strip()

    if own in ("", "Reverse"):
        return f"{_SOLE_LAYOUT_NAME} {own}".strip()

    return own


def _map_layout(
    metric: RawTrackLayoutDTO, english: RawTrackLayoutDTO, *, is_sole: bool
) -> Gt7TrackLayoutDTO:
    return Gt7TrackLayoutDTO(
        external_id=_parse_id(metric.id),
        track_external_id=_parse_id(metric.base_id),
        name=_layout_name(english, is_sole=is_sole),
        length_m=_whole(metric.length),
        straight_m=metric.straight,
        elevation_gap_m=metric.elevation_gap,
        corner_count=metric.corner_count,
    )


def _raise_if_any(errors: list[str], what: str) -> None:
    if not errors:
        return

    shown = errors[:_MAX_REPORTED_ERRORS]
    more = len(errors) - len(shown)
    suffix = f" (+{more} more)" if more else ""
    raise UpstreamError(f"Unexpected GT7 {what}: {'; '.join(shown)}{suffix}")


def map_track_layouts(tracklist: RawTracklistDTO) -> list[Gt7TrackLayoutDTO]:
    """Every layout or none, as for the car list."""
    if tracklist.metric.keys() != tracklist.english.keys():
        raise UpstreamError(
            "The GT7 track list has different layouts in its locales"
        )

    layout_counts = Counter(
        layout.base_id for layout in tracklist.metric.values()
    )
    mapped: list[Gt7TrackLayoutDTO] = []
    errors: list[str] = []

    for key, metric in tracklist.metric.items():
        try:
            mapped.append(
                _map_layout(
                    metric,
                    tracklist.english[key],
                    is_sole=layout_counts[metric.base_id] == 1,
                )
            )
        except _MappingError as err:
            errors.append(f"{key}: {err}")
        except ValidationError as err:
            errors.append(f"{key}: {summarize_validation_error(err)}")

    _raise_if_any(errors, "track layouts")
    return mapped


def map_tracks(tracklist: RawTracklistDTO) -> list[Gt7TrackDTO]:
    """GT7 lists layouts only; each one carries its track's name and
    country, which all of a track's layouts must agree on."""
    seen: dict[str, tuple[str, str]] = {}
    errors: list[str] = []

    for key, layout in tracklist.english.items():
        track = (layout.name_base.strip(), layout.country_name.strip())

        if seen.setdefault(layout.base_id, track) != track:
            errors.append(
                f"{key}: track {layout.base_id} is {track}, "
                f"elsewhere {seen[layout.base_id]}"
            )

    mapped: list[Gt7TrackDTO] = []

    for track_id, (name, country_name) in seen.items():
        try:
            mapped.append(
                Gt7TrackDTO(
                    external_id=_parse_id(track_id),
                    name=name,
                    country=_COUNTRIES.get(country_name),
                )
            )
        except _MappingError as err:
            errors.append(f"{track_id}: {err}")
        except ValidationError as err:
            errors.append(f"{track_id}: {summarize_validation_error(err)}")

    _raise_if_any(errors, "tracks")
    return mapped
