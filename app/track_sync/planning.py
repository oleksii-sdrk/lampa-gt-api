from collections.abc import Sequence

from app.gt7_tracklist.schemas import Gt7TrackDTO, Gt7TrackLayoutDTO
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind
from app.track_sync.schemas import (
    StoredTrackDTO,
    StoredTrackLayoutDTO,
    TrackLayoutSyncChangePlan,
    TrackSyncChangePlan,
)

# What GT7 owns of a stored layout. Its name is the admin's, and the track
# it belongs to never moves.
_LAYOUT_FIELDS = ("length_m", "straight_m", "elevation_gap_m", "corner_count")


def plan_track_changes(
    gt7_tracks: Sequence[Gt7TrackDTO],
    stored_tracks: Sequence[StoredTrackDTO],
) -> list[TrackSyncChangePlan]:
    """Only a new track is a change. A stored one keeps the admin's name and
    country, and whether it is archived follows from its layouts."""
    stored_external_ids = {t.external_id for t in stored_tracks}

    return [
        TrackSyncChangePlan(snapshot=snapshot)
        for snapshot in gt7_tracks
        if snapshot.external_id not in stored_external_ids
    ]


def _differs(
    stored: StoredTrackLayoutDTO, snapshot: Gt7TrackLayoutDTO
) -> bool:
    return any(
        getattr(stored, name) != getattr(snapshot, name)
        for name in _LAYOUT_FIELDS
    )


def plan_track_layout_changes(
    gt7_layouts: Sequence[Gt7TrackLayoutDTO],
    stored_layouts: Sequence[StoredTrackLayoutDTO],
) -> list[TrackLayoutSyncChangePlan]:
    gt7_by_external_id = {layout.external_id: layout for layout in gt7_layouts}
    stored_by_external_id = {
        layout.external_id: layout for layout in stored_layouts
    }
    plans: list[TrackLayoutSyncChangePlan] = []

    for external_id, snapshot in gt7_by_external_id.items():
        stored = stored_by_external_id.get(external_id)

        if stored is None:
            kind = TrackLayoutSyncChangeKind.CREATE
        elif stored.is_archived:
            # Back in GT7: restoring it also brings it up to date.
            kind = TrackLayoutSyncChangeKind.RESTORE
        elif _differs(stored, snapshot):
            kind = TrackLayoutSyncChangeKind.UPDATE
        else:
            continue

        plans.append(
            TrackLayoutSyncChangePlan(
                kind=kind,
                track_layout_id=stored.id if stored else None,
                external_id=external_id,
                snapshot=snapshot,
            )
        )

    for external_id, stored in stored_by_external_id.items():
        if external_id not in gt7_by_external_id and not stored.is_archived:
            plans.append(
                TrackLayoutSyncChangePlan(
                    kind=TrackLayoutSyncChangeKind.ARCHIVE,
                    track_layout_id=stored.id,
                    external_id=external_id,
                    snapshot=None,
                )
            )

    return plans
