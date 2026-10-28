from fastapi import APIRouter, Depends, status

from app.auth.dependencies import verify_admin
from app.core.db.lock import lock_track_sync
from app.track_sync.dependencies import TrackSyncServiceDep
from app.track_sync.schemas import TrackSyncStatsDTO

# The car sync's prefix: both sync the catalog, one GT7 list each.
track_sync_router = APIRouter(
    prefix="/catalog-sync",
    tags=["Catalog sync"],
    dependencies=[Depends(verify_admin)],
)


@track_sync_router.post(
    "/tracks",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(lock_track_sync)],
)
async def sync_tracks(service: TrackSyncServiceDep) -> TrackSyncStatsDTO:
    """Stages the differences between the GT7 track list and the stored
    tracks and layouts, replacing whatever an earlier sync staged."""
    return await service.run()
