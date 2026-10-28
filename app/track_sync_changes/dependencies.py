from typing import Annotated

from fastapi import Depends

from app.images.dependencies import ImageServiceDep
from app.track_sync_changes.repository import TrackSyncChangeRepository
from app.track_sync_changes.service import TrackSyncChangeService
from app.tracks.dependencies import TrackRepositoryDep


def make_track_sync_change_service(
    changes: Annotated[TrackSyncChangeRepository, Depends()],
    tracks: TrackRepositoryDep,
    images: ImageServiceDep,
) -> TrackSyncChangeService:
    return TrackSyncChangeService(changes, tracks, images)


type TrackSyncChangeServiceDep = Annotated[
    TrackSyncChangeService, Depends(make_track_sync_change_service)
]
