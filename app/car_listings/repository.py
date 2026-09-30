from typing import Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, select, update
from sqlalchemy.orm import joinedload, selectinload

from app.car_listings.model import CarListing
from app.car_listings.schemas import CarListingCreateDTO, CarListingUpdateDTO
from app.core.repositories.base import AbstractRepository


class CarListingRepository(
    AbstractRepository[CarListing, CarListingCreateDTO, CarListingUpdateDTO]
):
    entity_name = "Car listing"

    async def get_many(
        self,
        *,
        limit: int | None = None,
        offset: int = 0,
        filters: Sequence[ColumnElement[bool]] = (),
    ) -> Sequence[CarListing]:
        stmt = (
            select(CarListing)
            .options(selectinload(CarListing.car))
            .where(*filters)
            .limit(limit)
            .offset(offset)
            .order_by(CarListing.synced_at.desc())
        )
        result = await self._db.execute(stmt)
        rows = result.scalars().all()
        return rows

    async def get_one(self, *, id: UUID) -> CarListing | None:
        stmt = (
            select(CarListing)
            .options(joinedload(CarListing.car))
            .where(CarListing.car_id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()
        return row

    async def create_one(self, *, payload: CarListingCreateDTO) -> CarListing:
        row = CarListing(**payload.model_dump())
        self._db.add(row)
        await self._flush()
        await self._db.refresh(row)
        await self._db.refresh(row, attribute_names=["car"])
        return row

    async def update_one(
        self, *, id: UUID, payload: CarListingUpdateDTO
    ) -> CarListing | None:
        stmt = (
            select(CarListing)
            .options(joinedload(CarListing.car))
            .where(CarListing.car_id == id)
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

    async def delete_one(self, *, id: UUID) -> CarListing | None:
        stmt = (
            select(CarListing)
            .options(joinedload(CarListing.car))
            .where(CarListing.car_id == id)
        )
        result = await self._db.execute(stmt)
        row = result.scalar_one_or_none()

        if row is None:
            return None

        await self._db.delete(row)
        await self._flush()
        return row

    async def upsert_many(self, *, payload: Sequence[CarListingCreateDTO]) -> None:
        result = await self._db.execute(
            select(CarListing).where(
                CarListing.car_id.in_([item.car_id for item in payload])
            )
        )
        rows = {row.car_id: row for row in result.scalars()}

        for item in payload:
            row = rows.get(item.car_id)
            if row is None:
                row = rows[item.car_id] = CarListing(**item.model_dump())
                self._db.add(row)
                continue

            data = item.model_dump(exclude={"car_id", "price_in_brands_central"})
            for k, v in data.items():
                setattr(row, k, v)

        await self._flush()

    async def update_many(
        self, *, ids: Sequence[UUID], payload: CarListingUpdateDTO
    ) -> None:
        stmt = (
            update(CarListing)
            .where(CarListing.car_id.in_(ids))
            .values(**payload.model_dump(exclude_unset=True))
        )
        await self._db.execute(stmt)
        await self._flush()
