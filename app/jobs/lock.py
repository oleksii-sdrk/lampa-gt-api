from enum import IntEnum

from sqlalchemy import func, select

from app.core.db.session import DBSessionBeforeResponseDep
from app.jobs.exceptions import JobAlreadyRunningError


class JobLock(IntEnum):
    CONTENT_SYNC = 1


async def lock_content_sync(db: DBSessionBeforeResponseDep) -> None:
    acquired = await db.scalar(
        select(func.pg_try_advisory_xact_lock(JobLock.CONTENT_SYNC))
    )
    if not acquired:
        raise JobAlreadyRunningError()
