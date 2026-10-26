from fastapi import APIRouter, Depends, status

from app.auth.cron import get_cron_secret
from app.core.config import settings
from app.core.db.lock import lock_listings_sync
from app.jobs.dependencies import ListingsSyncServiceDep
from app.jobs.sync.listings.schemas import ListingsSyncStatsDTO

dependencies = [Depends(lock_listings_sync)]

if not settings.debug:
    dependencies.insert(0, Depends(get_cron_secret))

job_router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
    dependencies=dependencies,
)


@job_router.get("/listings-sync", status_code=status.HTTP_200_OK)
async def run_listings_sync(
    service: ListingsSyncServiceDep,
) -> ListingsSyncStatsDTO:
    return await service.run()
