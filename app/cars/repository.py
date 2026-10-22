from collections.abc import Mapping, Sequence
from typing import ClassVar
from uuid import UUID

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import joinedload

from app.cars.model import EXTERNAL_ID_UNIQUE, Car
from app.cars.schemas import CarCreateDTO, CarUpdateDTO
from app.core.db.errors import ConstraintMessage
from app.core.repositories.base import AbstractRepository


class CarRepository(AbstractRepository[Car, CarCreateDTO, CarUpdateDTO]):
    entity_name = "Car"
    constraint_messages: ClassVar[Mapping[str, ConstraintMessage]] = {
        EXTERNAL_ID_UNIQUE: ConstraintMessage(
            "car_external_id_taken",
            "A car with this external_id already exists",
            fields=("external_id",),
        ),
    }

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[Car]:
        stmt = (
            select(Car)
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(Car.created_at)
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> Car | None:
        stmt = select(Car).where(Car.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def create_one(self, *, payload: CarCreateDTO) -> Car:
        row = Car(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row, attribute_names=["manufacturer"])
        return row

    async def update_one(
        self, *, id: UUID, payload: CarUpdateDTO
    ) -> Car | None:
        stmt = select(Car).where(Car.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(row, k, v)

        await self._flush()
        return row

    async def delete_one(self, *, id: UUID) -> Car | None:
        stmt = select(Car).options(joinedload(Car.listing)).where(Car.id == id)
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row
