from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.car_sync_changes.model import CarSyncChange
from app.core.db.session import DBSessionDep
from app.manufacturers.model import Manufacturer


class CarSyncChangeRepository:
    def __init__(self, db: DBSessionDep):
        self._db = db

    def _select(self):
        # The stored car comes with its manufacturer (a joined relationship).
        return select(CarSyncChange).options(selectinload(CarSyncChange.car))

    async def get_many(
        self, *, ids: Sequence[UUID] | None = None
    ) -> Sequence[CarSyncChange]:
        stmt = self._select().order_by(CarSyncChange.external_id)

        if ids is not None:
            stmt = stmt.where(CarSyncChange.id.in_(ids))

        return (await self._db.scalars(stmt)).all()

    async def get_one(self, *, id: UUID) -> CarSyncChange | None:
        stmt = self._select().where(CarSyncChange.id == id)
        return await self._db.scalar(stmt)

    async def get_manufacturer_id(self, *, external_id: int) -> UUID | None:
        stmt = select(Manufacturer.id).where(
            Manufacturer.external_id == external_id
        )
        return await self._db.scalar(stmt)

    async def delete(self, change: CarSyncChange) -> None:
        await self._db.delete(change)
        await self._db.flush()
