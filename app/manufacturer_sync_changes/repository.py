from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.db.session import DBSessionDep
from app.manufacturer_sync_changes.model import ManufacturerSyncChange


class ManufacturerSyncChangeRepository:
    def __init__(self, db: DBSessionDep):
        self._db = db

    def _select(self):
        return select(ManufacturerSyncChange).options(
            selectinload(ManufacturerSyncChange.manufacturer)
        )

    async def get_many(
        self, *, ids: Sequence[UUID] | None = None
    ) -> Sequence[ManufacturerSyncChange]:
        stmt = self._select().order_by(ManufacturerSyncChange.brand)

        if ids is not None:
            stmt = stmt.where(ManufacturerSyncChange.id.in_(ids))

        return (await self._db.scalars(stmt)).all()

    async def get_one(self, *, id: UUID) -> ManufacturerSyncChange | None:
        stmt = self._select().where(ManufacturerSyncChange.id == id)
        return await self._db.scalar(stmt)

    async def delete(self, change: ManufacturerSyncChange) -> None:
        await self._db.delete(change)
        await self._db.flush()
