from typing import Any

import pytest

from app.core.exceptions import UpstreamError
from app.gt7_tracklist.mapping import map_track_layouts, map_tracks
from app.gt7_tracklist.schemas import RawTrackLayoutDTO, RawTracklistDTO
from app.tracks.enums import TrackCountry

# A layout as the ru chunk has it (only the fields the mapping reads).
VILLAGE: dict[str, Any] = {
    "id": "81f860",
    "baseId": "bbe708",
    "nameBase": "Alsace",
    "nameLong": "Alsace - Деревня",
    "countryName": "Франция",
    "length_v": 3013,
    "straight_v": 389,
    "elevationGap_v": 38.6,
    "cornerCount": 14,
}
# The same layout in gb: in miles, named in English.
VILLAGE_GB: dict[str, Any] = {
    **VILLAGE,
    "nameLong": "Alsace - Village",
    "countryName": "France",
    "length_v": 1.87,
    "straight_v": 0.24,
    "elevationGap_v": 0.02,
}


def layout(record: dict[str, Any], **changes: Any) -> RawTrackLayoutDTO:
    return RawTrackLayoutDTO.model_validate({**record, **changes})


def tracklist(
    *pairs: tuple[RawTrackLayoutDTO, RawTrackLayoutDTO],
) -> RawTracklistDTO:
    return RawTracklistDTO(
        metric={metric.id: metric for metric, _ in pairs},
        english={english.id: english for _, english in pairs},
        logo_chunk_urls={},
    )


def village(**changes: Any) -> tuple[RawTrackLayoutDTO, RawTrackLayoutDTO]:
    return layout(VILLAGE), layout(VILLAGE_GB, **changes)


def alsace_test_course() -> tuple[RawTrackLayoutDTO, RawTrackLayoutDTO]:
    """Another layout of Alsace: a track with only one names it otherwise."""
    return (
        layout(VILLAGE, id="42ea84"),
        layout(VILLAGE_GB, id="42ea84", nameLong="Alsace - Test Course"),
    )


def map_village(**changes: Any):
    mapped = map_track_layouts(
        tracklist(village(**changes), alsace_test_course())
    )
    return next(m for m in mapped if m.external_id == VILLAGE["id"])


def test_takes_the_numbers_in_metres_and_the_name_in_english():
    mapped = map_village()

    assert mapped.model_dump() == {
        "external_id": "81f860",
        "track_external_id": "bbe708",
        "name": "Village",
        "length_m": 3013,
        "straight_m": 389,
        "elevation_gap_m": 38.6,
        "corner_count": 14,
    }


@pytest.mark.parametrize(
    ("name_base", "name_long", "name"),
    [
        (
            "Willow Springs International Raceway",
            "Willow Springs International Raceway: Big Willow",
            "Big Willow",
        ),
        ("Nürburgring", "Nürburgring 24h", "24h"),
        ("Alsace", "Alsace", "Full Course"),
        (
            "Trial Mountain Circuit",
            "Trial Mountain Circuit Reverse",
            "Full Course Reverse",
        ),
        ("Broad Bean Raceway", "BB Raceway Reverse", "BB Raceway Reverse"),
        ("Alsace", "Alsace ", "Full Course"),
    ],
)
def test_suggests_the_layouts_own_part_of_the_long_name(
    name_base, name_long, name
):
    mapped = map_village(nameBase=name_base, nameLong=name_long)

    assert mapped.name == name


def test_names_the_only_layout_of_a_track_full_course():
    (mapped,) = map_track_layouts(
        tracklist(
            village(
                nameBase="Sportsland SUGO",
                nameLong="SUGO International Racing Course",
            )
        )
    )

    assert mapped.name == "Full Course"


def test_fails_when_the_locales_have_different_layouts():
    metric, english = village()

    with pytest.raises(UpstreamError):
        map_track_layouts(
            RawTracklistDTO(
                metric={metric.id: metric},
                english={"000000": english},
                logo_chunk_urls={},
            )
        )


def test_rejects_a_length_that_is_not_whole():
    with pytest.raises(UpstreamError):
        map_track_layouts(
            tracklist((layout(VILLAGE, length_v=3013.5), layout(VILLAGE_GB)))
        )


def test_maps_a_track_once_for_all_its_layouts():
    (mapped,) = map_tracks(tracklist(village(), alsace_test_course()))

    assert mapped.model_dump() == {
        "external_id": "bbe708",
        "name": "Alsace",
        "country": TrackCountry.FR,
    }


def test_leaves_an_unknown_country_to_the_admin():
    (mapped,) = map_tracks(tracklist(village(countryName="Portugal")))

    assert mapped.country is None


def test_fails_when_the_layouts_of_a_track_disagree():
    other = (
        layout(VILLAGE, id="42ea84"),
        layout(VILLAGE_GB, id="42ea84", nameBase="Alsace Village"),
    )

    with pytest.raises(UpstreamError):
        map_tracks(tracklist(village(), other))
