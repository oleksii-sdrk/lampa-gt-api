from collections import Counter

import httpx

from app.car_sync_changes.enums import CarSyncChangeKind
from app.catalog_sync.planning import (
    plan_car_changes,
    plan_manufacturer_changes,
)
from app.catalog_sync.repository import CatalogSyncRepository
from app.catalog_sync.schemas import CatalogSyncStatsDTO
from app.gt7_catalog.fetch import fetch_catalog
from app.gt7_catalog.mapping import map_cars, map_manufacturers
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind


class CatalogSyncService:
    """Compares the GT7 car catalog with the stored one and leaves every
    difference for the admin to approve or reject. It never writes to
    `manufacturers` or `cars` itself."""

    def __init__(self, repo: CatalogSyncRepository):
        self._repo = repo

    async def run(self) -> CatalogSyncStatsDTO:
        # Everything that can fail on GT7's side fails before any write.
        async with httpx.AsyncClient() as client:
            catalog = await fetch_catalog(client)

        gt7_manufacturers = map_manufacturers(catalog.tuners, catalog.cars)
        gt7_cars = map_cars(catalog.cars)

        manufacturer_plans = plan_manufacturer_changes(
            gt7_manufacturers, await self._repo.get_manufacturers()
        )
        car_plans = plan_car_changes(gt7_cars, await self._repo.get_cars())

        await self._repo.replace_changes(
            manufacturers=manufacturer_plans, cars=car_plans
        )

        manufacturer_counts = Counter(plan.kind for plan in manufacturer_plans)
        car_counts = Counter(plan.kind for plan in car_plans)

        return CatalogSyncStatsDTO(
            manufacturers={
                kind: manufacturer_counts[kind]
                for kind in ManufacturerSyncChangeKind
            },
            cars={kind: car_counts[kind] for kind in CarSyncChangeKind},
        )
