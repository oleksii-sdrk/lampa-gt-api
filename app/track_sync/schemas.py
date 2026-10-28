from uuid import UUID

from pydantic import BaseModel

from app.core.schemas.base import BaseDTO
from app.gt7_tracklist.schemas import Gt7TrackDTO, Gt7TrackLayoutDTO
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind

# --- Stored rows, as the sync compares them ----------------------------


class StoredTrackDTO(BaseDTO):
    external_id: str


class StoredTrackLayoutDTO(BaseDTO):
    id: UUID
    external_id: str
    is_archived: bool
    # The GT7 fields but the name, which is the admin's.
    length_m: int
    straight_m: float
    elevation_gap_m: float
    corner_count: int


# --- Planned changes ---------------------------------------------------


class TrackSyncChangePlan(BaseModel):
    snapshot: Gt7TrackDTO
    logo_url: str | None = None


class TrackLayoutSyncChangePlan(BaseModel):
    kind: TrackLayoutSyncChangeKind
    track_layout_id: UUID | None
    external_id: str
    # None only for `archive`: the layout is gone from GT7.
    snapshot: Gt7TrackLayoutDTO | None


# --- Response ----------------------------------------------------------


class TrackSyncStatsDTO(BaseModel):
    """How many changes wait for the admin now: new tracks, and layouts by
    the kind of change."""

    tracks: int
    layouts: dict[TrackLayoutSyncChangeKind, int]
