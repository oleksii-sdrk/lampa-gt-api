from enum import IntEnum

from sqlalchemy import func, select

from app.core.db.session import DBSessionBeforeResponseDep
from app.core.exceptions import ConflictError

# The two-int form of pg_try_advisory_xact_lock(int4, int4) has its own keyspace,
# separate from the single-bigint form, so these keys can't collide with any
# other advisory-lock user of the same database. Both must fit in int4.
LOCK_NAMESPACE = 0x6C616D70  # "lamp"


class SyncLock(IntEnum):
    LISTINGS_SYNC = 1
    CATALOG_SYNC = 2
    TRACK_SYNC = 3


class SyncAlreadyRunningError(ConflictError):
    def __init__(self) -> None:
        super().__init__(
            "Sync is already in progress", code="sync_already_running"
        )


# The lock is held until the transaction ends, so a sync that runs on the
# commit-before-response session keeps it until its writes are committed.
async def _lock(db: DBSessionBeforeResponseDep, sync: SyncLock) -> None:
    acquired = await db.scalar(
        select(func.pg_try_advisory_xact_lock(LOCK_NAMESPACE, sync))
    )
    if not acquired:
        raise SyncAlreadyRunningError()


async def lock_listings_sync(db: DBSessionBeforeResponseDep) -> None:
    await _lock(db, SyncLock.LISTINGS_SYNC)


async def lock_catalog_sync(db: DBSessionBeforeResponseDep) -> None:
    await _lock(db, SyncLock.CATALOG_SYNC)


async def lock_track_sync(db: DBSessionBeforeResponseDep) -> None:
    await _lock(db, SyncLock.TRACK_SYNC)
