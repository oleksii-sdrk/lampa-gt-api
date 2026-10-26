from fastapi import APIRouter, Depends, status

from app.auth.dependencies import verify_admin
from app.catalog_sync.dependencies import CatalogSyncServiceDep
from app.catalog_sync.schemas import CatalogSyncStatsDTO
from app.core.db.lock import lock_catalog_sync

catalog_sync_router = APIRouter(
    prefix="/catalog-sync",
    tags=["Catalog sync"],
    dependencies=[Depends(verify_admin)],
)


@catalog_sync_router.post(
    "/cars",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(lock_catalog_sync)],
)
async def sync_cars(service: CatalogSyncServiceDep) -> CatalogSyncStatsDTO:
    """Stages the differences between the GT7 car catalog and the stored
    manufacturers and cars, replacing whatever an earlier sync staged."""
    return await service.run()
