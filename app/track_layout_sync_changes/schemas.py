from datetime import datetime

from pydantic import BaseModel, PositiveInt

from app.core.schemas.base import BaseDTO, IDMixin, NonEmptyString
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind
from app.track_layouts.enums import Bop, TimeAtStart
from app.track_layouts.schemas import TrackLayoutPublicDTO


class TrackLayoutSyncChangeViewDTO(IDMixin, BaseDTO):
    kind: TrackLayoutSyncChangeKind
    created_at: datetime
    external_id: str
    # GT7's snapshot of the layout, the name a suggestion; all None for
    # `archive`.
    track_external_id: str | None
    name: str | None
    length_m: int | None
    straight_m: float | None
    elevation_gap_m: float | None
    corner_count: int | None
    # The stored layout the change is about; None for `create`.
    track_layout: TrackLayoutPublicDTO | None


class TrackLayoutSyncApproveDTO(BaseModel):
    """What GT7 does not have. Whatever is sent is stored with the change;
    a new layout takes GT7's suggested name unless another one is sent."""

    name: NonEmptyString | None = None
    bop: Bop | None = None
    pit_stop_s: PositiveInt | None = None
    has_rain: bool | None = None
    has_night: bool | None = None
    time_at_start_presets: list[TimeAtStart] | None = None
