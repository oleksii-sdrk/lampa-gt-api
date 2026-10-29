from fastapi import APIRouter, Depends, status

from app.auth.dependencies import verify_admin
from app.sync_changes.dependencies import SyncChangeServiceDep
from app.sync_changes.schemas import SyncSummaryDTO

sync_change_router = APIRouter(
    prefix="/sync-changes",
    tags=["Sync changes"],
    dependencies=[Depends(verify_admin)],
)


@sync_change_router.get("/summary", status_code=status.HTTP_200_OK)
async def get_sync_summary(service: SyncChangeServiceDep) -> SyncSummaryDTO:
    """How much the car and the track syncs left to review, in one request,
    without loading the changes themselves."""
    return await service.get_summary()
