from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from app.core.db.session import DBSessionDep
from app.track_sync_changes.model import TrackSyncChange


class TrackSyncChangeRepository:
    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get_many(
        self, *, ids: Sequence[UUID] | None = None
    ) -> Sequence[TrackSyncChange]:
        stmt = select(TrackSyncChange).order_by(TrackSyncChange.name)

        if ids is not None:
            stmt = stmt.where(TrackSyncChange.id.in_(ids))

        return (await self._db.scalars(stmt)).all()

    async def get_one(self, *, id: UUID) -> TrackSyncChange | None:
        return await self._db.get(TrackSyncChange, id)

    async def delete(self, change: TrackSyncChange) -> None:
        await self._db.delete(change)
        await self._db.flush()
