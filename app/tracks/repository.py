from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload

from app.core.repositories.base import AbstractRepository
from app.tracks.model import Track
from app.tracks.schemas import TrackCreateDTO, TrackUpdateDTO


class TrackRepository(AbstractRepository[Track, TrackCreateDTO, TrackUpdateDTO]):
    entity_name = "Track"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Track]:
        stmt = (
            select(Track)
            .options(selectinload(Track.layouts))
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(Track.created_at)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> Track | None:
        stmt = select(Track).options(joinedload(Track.layouts)).where(Track.id == id)
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()
        return row

    async def create_one(self, *, payload: TrackCreateDTO) -> Track:
        row = Track(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        await self._db.refresh(row, attribute_names=["layouts"])
        return row

    async def update_one(self, *, id: UUID, payload: TrackUpdateDTO) -> Track | None:
        stmt = select(Track).options(joinedload(Track.layouts)).where(Track.id == id)
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        await self._db.refresh(row)
        return row

    async def delete_one(self, *, id: UUID) -> Track | None:
        stmt = select(Track).options(joinedload(Track.layouts)).where(Track.id == id)
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row

    async def upsert_many(
        self, *, payload: Sequence[TrackCreateDTO]
    ) -> Sequence[Track]:
        result = await self._db.execute(
            select(Track).where(
                Track.external_id.in_([item.external_id for item in payload])
            )
        )
        rows = {row.external_id: row for row in result.scalars()}

        for item in payload:
            row = rows.get(item.external_id)
            if row is None:
                row = rows[item.external_id] = Track(**item.model_dump())
                self._db.add(row)
                continue

            # name may have been edited by hand after the first insert -- a sync
            # only ever sets it on a new row.
            for k, v in item.model_dump(exclude={"external_id", "name"}).items():
                setattr(row, k, v)

        await self._flush()
        return list(rows.values())
