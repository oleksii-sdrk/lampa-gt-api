import asyncio

import httpx

from app.cars.repository import CarRepository
from app.cars.schemas import CarCreateDTO
from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.chunks import (
    fetch_car_id_list,
    fetch_cars,
    fetch_countries,
    fetch_country_id_list,
    fetch_descriptions,
    fetch_tuners,
)
from app.jobs.sync.catalog.config import get_sync_locale
from app.jobs.sync.catalog.discover import discover_chunk_urls
from app.jobs.sync.catalog.exceptions import UnknownManufacturerExternalIdsError
from app.jobs.sync.catalog.mapping import map_brands, map_cars
from app.jobs.sync.catalog.schemas import CarSyncStatsDTO
from app.manufacturers.repository import ManufacturerRepository


class CatalogSyncService:
    def __init__(
        self, *, manufacturer_repo: ManufacturerRepository, car_repo: CarRepository
    ):
        self._manufacturer_repo = manufacturer_repo
        self._car_repo = car_repo

    async def run(self, *, locale: str | None = None) -> CarSyncStatsDTO:
        resolved_locale = get_sync_locale(locale)

        async with httpx.AsyncClient() as client:
            chunk_urls = await discover_chunk_urls(resolved_locale, client=client)

            try:
                async with asyncio.TaskGroup() as group:
                    car_id_list_task = group.create_task(
                        fetch_car_id_list(chunk_urls.car_id_list_url, client=client)
                    )
                    cars_task = group.create_task(
                        fetch_cars(chunk_urls.cars_url, client=client)
                    )
                    tuners_task = group.create_task(
                        fetch_tuners(chunk_urls.tuners_url, client=client)
                    )
                    descriptions_task = group.create_task(
                        fetch_descriptions(chunk_urls.descriptions_url, client=client)
                    )
                    countries_task = group.create_task(
                        fetch_countries(chunk_urls.countries_url, client=client)
                    )
                    country_id_list_task = group.create_task(
                        fetch_country_id_list(
                            chunk_urls.country_id_list_url, client=client
                        )
                    )
            except* UpstreamError as errors:
                # A TaskGroup wraps failures in an ExceptionGroup, which the
                # AppError handler wouldn't recognise -- turn it back into a
                # single UpstreamError (unexpected non-upstream errors stay
                # grouped and surface as a plain 500).
                raise UpstreamError(
                    "; ".join(str(err) for err in errors.exceptions)
                ) from errors

        car_id_list = car_id_list_task.result()
        cars_by_id = cars_task.result()
        tuners_by_id = tuners_task.result()
        descriptions_by_id = descriptions_task.result()
        countries_by_id = countries_task.result()
        country_id_list = country_id_list_task.result()

        brands = map_brands(tuners_by_id)
        mapped = map_cars(
            locale=resolved_locale,
            car_id_list=car_id_list,
            cars_by_id=cars_by_id,
            countries_by_id=countries_by_id,
            descriptions_by_id=descriptions_by_id,
        )

        # Both repos share the one request-scoped session (see
        # app/core/db/session.py): if anything below raises, everything
        # written so far is rolled back.
        manufacturers = await self._manufacturer_repo.upsert_many(payload=brands)
        manufacturer_id_by_external_id = {m.external_id: m.id for m in manufacturers}

        unresolved = {
            spec.manufacturer_external_id
            for spec in mapped.cars
            if spec.manufacturer_external_id not in manufacturer_id_by_external_id
        }
        if unresolved:
            raise UnknownManufacturerExternalIdsError(sorted(unresolved))

        await self._car_repo.upsert_many(
            payload=[
                CarCreateDTO(
                    **spec.model_dump(exclude={"manufacturer_external_id"}),
                    manufacturer_id=manufacturer_id_by_external_id[
                        spec.manufacturer_external_id
                    ],
                )
                for spec in mapped.cars
            ]
        )

        missing_country_ids = sorted(
            set(mapped.missing_country_ids)
            | {cid for cid in country_id_list if cid not in countries_by_id}
        )

        return CarSyncStatsDTO(
            locale=resolved_locale,
            brands_upserted=len(brands),
            cars_upserted=len(mapped.cars),
            car_ids_seen=len(car_id_list),
            unknown_country_count=mapped.unknown_country_count,
            missing_car_ids=mapped.missing_ids,
            rejected_car_ids=mapped.rejected_car_ids,
            missing_country_ids=missing_country_ids,
            parse_errors=mapped.parse_errors,
        )
