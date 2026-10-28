from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.db.session import DBSessionDep
from app.track_layout_sync_changes.model import TrackLayoutSyncChange
from app.tracks.model import Track


class TrackLayoutSyncChangeRepository:
    def __init__(self, db: DBSessionDep):
        self._db = db

    def _select(self):
        return select(TrackLayoutSyncChange).options(
            selectinload(TrackLayoutSyncChange.track_layout)
        )

    async def get_many(
        self, *, ids: Sequence[UUID] | None = None
    ) -> Sequence[TrackLayoutSyncChange]:
        stmt = self._select().order_by(TrackLayoutSyncChange.external_id)

        if ids is not None:
            stmt = stmt.where(TrackLayoutSyncChange.id.in_(ids))

        return (await self._db.scalars(stmt)).all()

    async def get_one(self, *, id: UUID) -> TrackLayoutSyncChange | None:
        stmt = self._select().where(TrackLayoutSyncChange.id == id)
        return await self._db.scalar(stmt)

    async def get_track_id(self, *, external_id: str) -> UUID | None:
        stmt = select(Track.id).where(Track.external_id == external_id)
        return await self._db.scalar(stmt)

    async def delete(self, change: TrackLayoutSyncChange) -> None:
        await self._db.delete(change)
        await self._db.flush()
