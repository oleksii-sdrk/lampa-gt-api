from fastapi import APIRouter, Depends, status

from app.auth.cron import get_cron_secret
from app.jobs.dependencies import CatalogSyncServiceDep, ListingsSyncServiceDep
from app.jobs.lock import lock_content_sync
from app.jobs.sync.catalog.schemas import CarSyncStatsDTO
from app.jobs.sync.listings.schemas import ListingsSyncStatsDTO

job_router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
    dependencies=[
        Depends(get_cron_secret),
        Depends(lock_content_sync),
    ],
)


@job_router.get("/catalog-sync", status_code=status.HTTP_200_OK)
async def run_catalog_sync(service: CatalogSyncServiceDep) -> CarSyncStatsDTO:
    return await service.run()


@job_router.get("/listings-sync", status_code=status.HTTP_200_OK)
async def run_listings_sync(service: ListingsSyncServiceDep) -> ListingsSyncStatsDTO:
    return await service.run()
