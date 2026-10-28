from typing import Annotated

from fastapi import Depends

from app.core.db.session import DBSessionBeforeResponseDep
from app.track_sync.repository import TrackSyncRepository
from app.track_sync.service import TrackSyncService

# Built on the commit-before-response session (see app/core/db/session.py),
# the one the sync lock holds: a success means the changes are stored.


def make_track_sync_service(
    db: DBSessionBeforeResponseDep,
) -> TrackSyncService:
    return TrackSyncService(TrackSyncRepository(db))


type TrackSyncServiceDep = Annotated[
    TrackSyncService, Depends(make_track_sync_service)
]
