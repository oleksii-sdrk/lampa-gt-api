from enum import IntEnum

from sqlalchemy import func, select

from app.core.db.session import DBSessionBeforeResponseDep
from app.jobs.exceptions import JobAlreadyRunningError

# The two-int form of pg_try_advisory_xact_lock(int4, int4) has its own keyspace,
# separate from the single-bigint form, so these keys can't collide with any
# other advisory-lock user of the same database. Both must fit in int4.
LOCK_NAMESPACE = 0x6C616D70  # "lamp"


class JobLock(IntEnum):
    CONTENT_SYNC = 1
    CATALOG_SYNC = 2


async def _lock(db: DBSessionBeforeResponseDep, job: JobLock) -> None:
    acquired = await db.scalar(
        select(func.pg_try_advisory_xact_lock(LOCK_NAMESPACE, job))
    )
    if not acquired:
        raise JobAlreadyRunningError()


async def lock_content_sync(db: DBSessionBeforeResponseDep) -> None:
    await _lock(db, JobLock.CONTENT_SYNC)


async def lock_catalog_sync(db: DBSessionBeforeResponseDep) -> None:
    await _lock(db, JobLock.CATALOG_SYNC)
