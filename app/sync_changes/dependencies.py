from typing import Annotated

from fastapi import Depends

from app.sync_changes.repository import SyncChangeRepository
from app.sync_changes.service import SyncChangeService


def make_sync_change_service(
    changes: Annotated[SyncChangeRepository, Depends()],
) -> SyncChangeService:
    return SyncChangeService(changes)


type SyncChangeServiceDep = Annotated[
    SyncChangeService, Depends(make_sync_change_service)
]
