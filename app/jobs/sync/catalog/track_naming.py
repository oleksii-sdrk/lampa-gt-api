from dataclasses import dataclass

# Characters that may sit between a track name and the layout part of a GT7
# `nameLong`: "Sardegna - Road Track - A", "Willow Springs International
# Raceway: Big Willow", "Lake Louise Long Track".
_SEPARATORS = " -:"


@dataclass(frozen=True)
class TrackNameOverride:
    # Replaces the raw `nameBase` as the track's name.
    name: str | None = None
    # Extra prefixes stripped from a layout's `nameLong`, for layouts GT7
    # names after a short form of the track ("Daytona Tri-Oval").
    layout_prefixes: tuple[str, ...] = ()


# Keyed by GT7's baseId. Only the tracks whose `nameBase` can't be used as-is:
# everything else is derived by stripping `nameBase` off `nameLong`.
TRACK_NAME_OVERRIDES: dict[str, TrackNameOverride] = {
    # nameBase "24 Heures du Mans Racing Circuit": "Racing Circuit" is a layout.
    "1d5980": TrackNameOverride(name="24 Heures du Mans"),
    # nameBase "Grand Valley - Highway 1": "Highway 1" is a layout, and the
    # track also has "South" layouts.
    "df54ec": TrackNameOverride(name="Grand Valley"),
    # nameBase "Mount Panorama Circuit", layout "Mount Panorama Motor Racing Circuit".
    "28b64f": TrackNameOverride(name="Mount Panorama"),
    "d1f17e": TrackNameOverride(layout_prefixes=("Daytona",)),
    "e6ef89": TrackNameOverride(layout_prefixes=("Watkins Glen",)),
    "184eaa": TrackNameOverride(layout_prefixes=("BB Raceway",)),
    "000971": TrackNameOverride(layout_prefixes=("Spa",)),
}


@dataclass(frozen=True)
class LayoutName:
    name: str
    # False when no known prefix matched and `name` is the full `nameLong`
    # as a fallback -- a layout worth a look by hand.
    fully_parsed: bool


def derive_track_name(base_id: str, name_base: str) -> str:
    override = TRACK_NAME_OVERRIDES.get(base_id)
    if override is not None and override.name is not None:
        return override.name.strip()
    return name_base.strip()


def _strip_prefix(name_long: str, prefix: str) -> str | None:
    """The part of `name_long` after `prefix` (and its separators), or None if
    `name_long` doesn't start with `prefix` at a word boundary."""
    if name_long == prefix:
        return ""
    if name_long.startswith(prefix) and name_long[len(prefix)] in _SEPARATORS:
        return name_long[len(prefix) :].lstrip(_SEPARATORS)
    return None


def derive_layout_name(*, base_id: str, track_name: str, name_long: str) -> LayoutName:
    override = TRACK_NAME_OVERRIDES.get(base_id)
    prefixes = {track_name, *(override.layout_prefixes if override else ())}

    for prefix in sorted(prefixes, key=len, reverse=True):
        rest = _strip_prefix(name_long, prefix)
        if rest is None:
            continue
        # The track's default layout is named exactly like the track: nothing
        # left to strip, so keep the full name (expected, not a parse miss).
        return LayoutName(name=rest or name_long, fully_parsed=True)

    return LayoutName(name=name_long, fully_parsed=False)
