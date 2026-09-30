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
    fetch_track_id_list,
    fetch_track_metrics,
    fetch_track_names,
    fetch_track_thumbnail_url,
    fetch_tuners,
)
from app.jobs.sync.catalog.config import get_sync_locale
from app.jobs.sync.catalog.discover import (
    discover_chunk_urls,
    discover_track_chunk_urls,
)
from app.jobs.sync.catalog.exceptions import UnknownManufacturerExternalIdsError
from app.jobs.sync.catalog.mapping import map_brands, map_cars, map_tracks
from app.jobs.sync.catalog.schemas import CatalogSyncStatsDTO
from app.manufacturers.repository import ManufacturerRepository
from app.track_layouts.repository import TrackLayoutRepository
from app.track_layouts.schemas import TrackLayoutCreateDTO
from app.tracks.repository import TrackRepository


class CatalogSyncService:
    def __init__(
        self,
        *,
        manufacturer_repo: ManufacturerRepository,
        car_repo: CarRepository,
        track_repo: TrackRepository,
        track_layout_repo: TrackLayoutRepository,
    ):
        self._manufacturer_repo = manufacturer_repo
        self._car_repo = car_repo
        self._track_repo = track_repo
        self._track_layout_repo = track_layout_repo

    async def run(self, *, locale: str | None = None) -> CatalogSyncStatsDTO:
        resolved_locale = get_sync_locale(locale)

        async with httpx.AsyncClient() as client:
            chunk_urls = await discover_chunk_urls(resolved_locale, client=client)
            track_chunk_urls = await discover_track_chunk_urls(client=client)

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
                    track_id_list_task = group.create_task(
                        fetch_track_id_list(
                            track_chunk_urls.track_id_list_url, client=client
                        )
                    )
                    track_metrics_task = group.create_task(
                        fetch_track_metrics(
                            track_chunk_urls.tracks_metric_url, client=client
                        )
                    )
                    track_names_task = group.create_task(
                        fetch_track_names(
                            track_chunk_urls.tracks_names_url, client=client
                        )
                    )
                    track_thumbnail_tasks = {
                        base_id: group.create_task(
                            fetch_track_thumbnail_url(url, client=client)
                        )
                        for base_id, url in track_chunk_urls.thumbnail_chunk_urls.items()
                    }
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
        track_id_list = track_id_list_task.result()
        track_metrics_by_id = track_metrics_task.result()
        track_names_by_id = track_names_task.result()
        track_thumbnail_urls_by_base_id = {
            base_id: task.result() for base_id, task in track_thumbnail_tasks.items()
        }

        brands = map_brands(tuners_by_id)
        mapped = map_cars(
            locale=resolved_locale,
            car_id_list=car_id_list,
            cars_by_id=cars_by_id,
            countries_by_id=countries_by_id,
            descriptions_by_id=descriptions_by_id,
        )
        # Raises on any inconsistency, before anything is written.
        mapped_tracks = map_tracks(
            track_id_list=track_id_list,
            metrics_by_id=track_metrics_by_id,
            names_by_id=track_names_by_id,
            thumbnail_urls_by_base_id=track_thumbnail_urls_by_base_id,
        )

        # All repos share the one request-scoped session (see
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

        tracks = await self._track_repo.upsert_many(payload=mapped_tracks.tracks)
        track_id_by_external_id = {t.external_id: t.id for t in tracks}

        await self._track_layout_repo.upsert_many(
            payload=[
                TrackLayoutCreateDTO(
                    **spec.model_dump(exclude={"track_external_id"}),
                    track_id=track_id_by_external_id[spec.track_external_id],
                )
                for spec in mapped_tracks.layouts
            ]
        )

        missing_country_ids = sorted(
            set(mapped.missing_country_ids)
            | {cid for cid in country_id_list if cid not in countries_by_id}
        )

        return CatalogSyncStatsDTO(
            locale=resolved_locale,
            brands_upserted=len(brands),
            cars_upserted=len(mapped.cars),
            car_ids_seen=len(car_id_list),
            unknown_country_count=mapped.unknown_country_count,
            missing_car_ids=mapped.missing_ids,
            rejected_car_ids=mapped.rejected_car_ids,
            missing_country_ids=missing_country_ids,
            parse_errors=mapped.parse_errors,
            tracks_upserted=len(mapped_tracks.tracks),
            layouts_upserted=len(mapped_tracks.layouts),
            partially_parsed_layout_ids=mapped_tracks.partially_parsed_layout_ids,
        )
