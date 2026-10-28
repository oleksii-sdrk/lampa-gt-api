from typing import Any
from uuid import uuid4

from app.gt7_tracklist.schemas import Gt7TrackDTO, Gt7TrackLayoutDTO
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind
from app.track_sync.planning import (
    plan_track_changes,
    plan_track_layout_changes,
)
from app.track_sync.schemas import StoredTrackDTO, StoredTrackLayoutDTO

VILLAGE: dict[str, Any] = {
    "external_id": "81f860",
    "track_external_id": "bbe708",
    "name": "Village",
    "length_m": 3013,
    "straight_m": 389.0,
    "elevation_gap_m": 38.6,
    "corner_count": 14,
}


def gt7_layout(**changes: Any) -> Gt7TrackLayoutDTO:
    return Gt7TrackLayoutDTO.model_validate({**VILLAGE, **changes})


def stored_layout(
    *, is_archived: bool = False, **changes: Any
) -> StoredTrackLayoutDTO:
    data = {**VILLAGE, **changes}
    # The stored layout's own name and track are not compared.
    data.pop("name")
    data.pop("track_external_id")

    return StoredTrackLayoutDTO.model_validate(
        {**data, "id": uuid4(), "is_archived": is_archived}
    )


def kinds(plans) -> list:
    return [plan.kind for plan in plans]


def test_a_layout_that_matches_needs_nothing():
    assert plan_track_layout_changes([gt7_layout()], [stored_layout()]) == []


def test_a_layout_named_otherwise_needs_nothing():
    stored = stored_layout()

    assert (
        plan_track_layout_changes([gt7_layout(name="Деревня")], [stored]) == []
    )


def test_a_new_layout_is_created():
    (plan,) = plan_track_layout_changes([gt7_layout()], [])

    assert plan.kind == TrackLayoutSyncChangeKind.CREATE
    assert plan.track_layout_id is None
    assert plan.snapshot == gt7_layout()


def test_a_layout_whose_numbers_changed_is_updated():
    stored = stored_layout()

    (plan,) = plan_track_layout_changes(
        [gt7_layout(corner_count=15)], [stored]
    )

    assert plan.kind == TrackLayoutSyncChangeKind.UPDATE
    assert plan.track_layout_id == stored.id


def test_a_layout_gone_from_gt7_is_archived_once():
    stored = stored_layout()
    archived = stored_layout(external_id="42ea84", is_archived=True)

    (plan,) = plan_track_layout_changes([], [stored, archived])

    assert plan.kind == TrackLayoutSyncChangeKind.ARCHIVE
    assert plan.track_layout_id == stored.id
    assert plan.snapshot is None


def test_an_archived_layout_back_in_gt7_is_restored():
    stored = stored_layout(is_archived=True)

    assert kinds(plan_track_layout_changes([gt7_layout()], [stored])) == [
        TrackLayoutSyncChangeKind.RESTORE
    ]


def test_only_a_new_track_is_a_change():
    alsace = Gt7TrackDTO(external_id="bbe708", name="Alsace", country="fr")
    sugo = Gt7TrackDTO(
        external_id="30cb0b", name="Sportsland SUGO", country="jp"
    )

    (plan,) = plan_track_changes(
        [alsace, sugo], [StoredTrackDTO(external_id="bbe708")]
    )

    assert plan.snapshot == sugo
    assert plan.logo_url is None
