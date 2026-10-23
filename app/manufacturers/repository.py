from collections.abc import Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload

from app.core.db.errors import ConstraintMessage
from app.core.repositories.base import AbstractRepository
from app.manufacturers.model import (
    BRAND_UNIQUE,
    EXTERNAL_ID_UNIQUE,
    Manufacturer,
)
from app.manufacturers.schemas import (
    ManufacturerCreateDTO,
    ManufacturerUpdateDTO,
)


class ManufacturerRepository(
    AbstractRepository[
        Manufacturer,
        ManufacturerCreateDTO,
        ManufacturerUpdateDTO,
    ]
):
    entity_name = "Manufacturer"
    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        BRAND_UNIQUE: ConstraintMessage(
            "manufacturer_brand_taken",
            "A manufacturer with this brand already exists",
            fields=("brand",),
        ),
        EXTERNAL_ID_UNIQUE: ConstraintMessage(
            "manufacturer_external_id_taken",
            "A manufacturer with this external_id already exists",
            fields=("external_id",),
        ),
    }

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Manufacturer]:
        stmt = (
            select(Manufacturer)
            .options(selectinload(Manufacturer.cars))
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
            .options(joinedload(Manufacturer.cars))
            .where(Manufacturer.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()
        return row

    async def create_one(
        self, *, payload: ManufacturerCreateDTO
    ) -> Manufacturer:
        row = Manufacturer(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        return row

    async def update_one(
        self, *, id: UUID, payload: ManufacturerUpdateDTO
    ) -> Manufacturer | None:
        stmt = (
            select(Manufacturer)
            .options(joinedload(Manufacturer.cars))
            .where(Manufacturer.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.unique().scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        return row

    # The cars are left unloaded: the database deletes them along.
    async def delete_one(self, *, id: UUID) -> Manufacturer | None:
        stmt = select(Manufacturer).where(Manufacturer.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row
