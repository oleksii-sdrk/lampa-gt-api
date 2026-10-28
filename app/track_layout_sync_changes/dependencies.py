from typing import Annotated

from fastapi import Depends

from app.track_layout_sync_changes.repository import (
    TrackLayoutSyncChangeRepository,
)
from app.track_layout_sync_changes.service import (
    TrackLayoutSyncChangeService,
)
from app.track_layouts.dependencies import TrackLayoutRepositoryDep


def make_track_layout_sync_change_service(
    changes: Annotated[TrackLayoutSyncChangeRepository, Depends()],
    layouts: TrackLayoutRepositoryDep,
) -> TrackLayoutSyncChangeService:
    return TrackLayoutSyncChangeService(changes, layouts)


type TrackLayoutSyncChangeServiceDep = Annotated[
    TrackLayoutSyncChangeService,
    Depends(make_track_layout_sync_change_service),
]
