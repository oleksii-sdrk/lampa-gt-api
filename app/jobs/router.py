from fastapi import APIRouter, Depends, status

from app.auth.cron import get_cron_secret
from app.core.config import settings
from app.jobs.dependencies import CatalogSyncServiceDep, ListingsSyncServiceDep
from app.jobs.lock import lock_content_sync
from app.jobs.sync.catalog.schemas import CatalogSyncStatsDTO
from app.jobs.sync.listings.schemas import ListingsSyncStatsDTO

dependencies = [Depends(lock_content_sync)]

if not settings.debug:
    dependencies.insert(0, Depends(get_cron_secret))

job_router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
    dependencies=dependencies,
)


@job_router.get("/catalog-sync", status_code=status.HTTP_200_OK)
async def run_catalog_sync(service: CatalogSyncServiceDep) -> CatalogSyncStatsDTO:
    return await service.run()


@job_router.get("/listings-sync", status_code=status.HTTP_200_OK)
async def run_listings_sync(service: ListingsSyncServiceDep) -> ListingsSyncStatsDTO:
    return await service.run()
