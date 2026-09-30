from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload

from app.core.repositories.base import AbstractRepository
from app.manufacturers.model import Manufacturer
from app.manufacturers.schemas import ManufacturerCreateDTO, ManufacturerUpdateDTO


class ManufacturerRepository(
    AbstractRepository[
        Manufacturer,
        ManufacturerCreateDTO,
        ManufacturerUpdateDTO,
    ]
):
    entity_name = "Manufacturer"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Manufacturer]:
        stmt = (
            select(Manufacturer)
            .options(selectinload(Manufacturer.car_list))
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(Manufacturer.created_at)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> Manufacturer | None:
        stmt = (
            select(Manufacturer)
            .options(joinedload(Manufacturer.car_list))
            .where(Manufacturer.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()
        return row

    async def create_one(self, *, payload: ManufacturerCreateDTO) -> Manufacturer:
        row = Manufacturer(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        return row

    async def update_one(
        self, *, id: UUID, payload: ManufacturerUpdateDTO
    ) -> Manufacturer | None:
        stmt = (
            select(Manufacturer)
            .options(joinedload(Manufacturer.car_list))
            .where(Manufacturer.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        await self._db.refresh(row)
        return row

    async def delete_one(self, *, id: UUID) -> Manufacturer | None:
        stmt = (
            select(Manufacturer)
            .options(joinedload(Manufacturer.car_list))
            .where(Manufacturer.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row

    async def upsert_many(
        self, *, payload: Sequence[ManufacturerCreateDTO]
    ) -> Sequence[Manufacturer]:
        result = await self._db.execute(
            select(Manufacturer).where(
                Manufacturer.external_id.in_([item.external_id for item in payload])
            )
        )
        rows = {row.external_id: row for row in result.scalars()}

        for item in payload:
            row = rows.get(item.external_id)
            if row is None:
                row = rows[item.external_id] = Manufacturer(**item.model_dump())
                self._db.add(row)
                continue

            for k, v in item.model_dump(exclude={"external_id"}).items():
                setattr(row, k, v)

        await self._flush()
        return list(rows.values())
