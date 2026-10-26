from typing import Annotated

from fastapi import Depends

from app.catalog_sync.repository import CatalogSyncRepository
from app.catalog_sync.service import CatalogSyncService
from app.core.db.session import DBSessionBeforeResponseDep

# Built on the commit-before-response session (see app/core/db/session.py),
# the one the sync lock holds: a success means the changes are stored.


def make_catalog_sync_service(
    db: DBSessionBeforeResponseDep,
) -> CatalogSyncService:
    return CatalogSyncService(CatalogSyncRepository(db))


type CatalogSyncServiceDep = Annotated[
    CatalogSyncService, Depends(make_catalog_sync_service)
]
