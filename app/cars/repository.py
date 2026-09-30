from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload, selectinload

from app.cars.model import Car
from app.cars.schemas import CarCreateDTO, CarUpdateDTO
from app.core.repositories.base import AbstractRepository


class CarRepository(AbstractRepository[Car, CarCreateDTO, CarUpdateDTO]):
    entity_name = "Car"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Car]:
        stmt = (
            select(Car)
            .options(selectinload(Car.manufacturer))
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(Car.created_at)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> Car | None:
        stmt = select(Car).options(joinedload(Car.manufacturer)).where(Car.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def create_one(self, *, payload: CarCreateDTO) -> Car:
        row = Car(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        await self._db.refresh(row, attribute_names=["manufacturer"])
        return row

    async def update_one(self, *, id: UUID, payload: CarUpdateDTO) -> Car | None:
        stmt = select(Car).options(joinedload(Car.manufacturer)).where(Car.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        await self._db.refresh(row)
        return row

    async def delete_one(self, *, id: UUID) -> Car | None:
        stmt = (
            select(Car)
            .options(
                joinedload(Car.manufacturer),
                joinedload(Car.listing),
            )
            .where(Car.id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row
