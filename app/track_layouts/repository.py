from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload

from app.core.repositories.base import AbstractRepository
from app.track_layouts.model import TrackLayout
from app.track_layouts.schemas import TrackLayoutCreateDTO, TrackLayoutUpdateDTO


class TrackLayoutRepository(
    AbstractRepository[TrackLayout, TrackLayoutCreateDTO, TrackLayoutUpdateDTO]
):
    entity_name = "Track layout"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[TrackLayout]:
        stmt = (
            select(TrackLayout)
            .options(selectinload(TrackLayout.track))
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(TrackLayout.created_at)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> TrackLayout | None:
        stmt = (
            select(TrackLayout)
            .options(joinedload(TrackLayout.track))
            .where(TrackLayout.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def create_one(self, *, payload: TrackLayoutCreateDTO) -> TrackLayout:
        row = TrackLayout(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        await self._db.refresh(row, attribute_names=["track"])
        return row

    async def update_one(
        self, *, id: UUID, payload: TrackLayoutUpdateDTO
    ) -> TrackLayout | None:
        stmt = (
            select(TrackLayout)
            .options(joinedload(TrackLayout.track))
            .where(TrackLayout.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        await self._db.refresh(row)
        return row

    async def delete_one(self, *, id: UUID) -> TrackLayout | None:
        stmt = (
            select(TrackLayout)
            .options(joinedload(TrackLayout.track))
            .where(TrackLayout.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row
