from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.car_sync_changes.model import CarSyncChange
from app.cars.model import Car
from app.catalog_sync.schemas import (
    CarSyncChangePlan,
    ManufacturerSyncChangePlan,
    StoredCarDTO,
    StoredManufacturerDTO,
)
from app.manufacturer_sync_changes.model import ManufacturerSyncChange
from app.manufacturers.model import Manufacturer


class CatalogSyncRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_manufacturers(self) -> list[StoredManufacturerDTO]:
        rows = (await self._db.scalars(select(Manufacturer))).all()
        return [StoredManufacturerDTO.model_validate(row) for row in rows]

    async def get_cars(self) -> list[StoredCarDTO]:
        # Archived ones too: a car back in GT7 is to be restored. The
        # manufacturer is always loaded with the car.
        rows = (await self._db.scalars(select(Car))).unique().all()
        return [StoredCarDTO.model_validate(row) for row in rows]

    async def replace_changes(
        self,
        *,
        manufacturers: Sequence[ManufacturerSyncChangePlan],
        cars: Sequence[CarSyncChangePlan],
    ) -> None:
        """The changes waiting for the admin become exactly these: whatever an
        earlier sync left is either planned again or no longer true."""
        await self._db.execute(delete(ManufacturerSyncChange))
        await self._db.execute(delete(CarSyncChange))

        self._db.add_all(
            ManufacturerSyncChange(
                kind=plan.kind,
                manufacturer_id=plan.manufacturer_id,
                **plan.snapshot.model_dump(),
            )
            for plan in manufacturers
        )
        self._db.add_all(
            CarSyncChange(
                kind=plan.kind,
                car_id=plan.car_id,
                external_id=plan.external_id,
                **(
                    plan.snapshot.model_dump(exclude={"external_id"})
                    if plan.snapshot
                    else {}
                ),
            )
            for plan in cars
        )
        await self._db.flush()
