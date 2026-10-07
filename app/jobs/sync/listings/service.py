from datetime import UTC, datetime
from uuid import UUID

import httpx

from app.car_listings.enums import ListingStatus
from app.car_listings.model import CarListing
from app.car_listings.repository import CarListingRepository
from app.car_listings.schemas import CarListingCreateDTO, CarListingUpdateDTO
from app.cars.model import Car
from app.cars.repository import CarRepository
from app.jobs.sync.listings.config import GT7_LISTINGS_DATA_URL
from app.jobs.sync.listings.feed_index import index_feed_entries
from app.jobs.sync.listings.fetch import fetch_listings_snapshot
from app.jobs.sync.listings.schemas import (
    ExistingVisibleListingDTO,
    ListingsSyncStatsDTO,
)
from app.jobs.sync.listings.sync_plan import plan_listings_sync


class ListingsSyncService:
    def __init__(
        self,
        *,
        listing_repo: CarListingRepository,
        car_repo: CarRepository,
        data_url: str | None = None,
    ):
        self._listing_repo = listing_repo
        self._car_repo = car_repo
        self._data_url = data_url or GT7_LISTINGS_DATA_URL

    async def run(self) -> ListingsSyncStatsDTO:
        synced_at = datetime.now(UTC)

        async with httpx.AsyncClient() as client:
            feed = await fetch_listings_snapshot(
                url=self._data_url, client=client
            )

        feed_entries = index_feed_entries(feed)

        existing_visible = await self._listing_repo.get_many(
            filters=[CarListing.status != ListingStatus.SOLDOUT]
        )
        feed_cars = await self._car_repo.get_many(
            filters=[
                Car.external_id.in_(
                    {entry.car_id for entry in feed_entries.values()}
                )
            ]
        )
        car_by_external_id = {car.external_id: car for car in feed_cars}
        listing_car_uuid_by_external_id = {
            row.car.external_id: row.car_id for row in existing_visible
        }

        plan = plan_listings_sync(
            feed_entries=feed_entries,
            existing_visible=[
                ExistingVisibleListingDTO(
                    car_id=row.car.external_id,
                    dealership=row.dealership,
                    status=row.status,
                    estimate_days=row.estimate_days,
                    price=row.price,
                    price_in_brands_central=row.price_in_brands_central,
                    is_new=row.is_new,
                    last_seen_at=row.last_seen_at,
                    synced_at=row.synced_at,
                )
                for row in existing_visible
            ],
            synced_at=synced_at,
        )

        skipped_unknown_car_ids: list[int] = []

        payloads: dict[UUID, CarListingCreateDTO] = {}
        for planned in plan.upserts:
            car = car_by_external_id.get(planned.car_id)
            if car is None:
                skipped_unknown_car_ids.append(planned.car_id)
                continue

            payloads[car.id] = CarListingCreateDTO(
                car_id=car.id,
                dealership=planned.dealership,
                status=planned.status,
                estimate_days=planned.estimate_days,
                price=planned.price,
                price_in_brands_central=car.price,
                is_new=planned.is_new,
                last_seen_at=planned.last_seen_at,
                synced_at=planned.synced_at,
            )

        await self._listing_repo.upsert_many(payload=list(payloads.values()))

        absent_car_uuids = [
            listing_car_uuid_by_external_id[car_id]
            for car_id in plan.absent_car_ids
        ]
        if absent_car_uuids:
            await self._listing_repo.update_many(
                ids=absent_car_uuids,
                payload=CarListingUpdateDTO(
                    status=ListingStatus.SOLDOUT,
                    estimate_days=0,
                    synced_at=synced_at,
                ),
            )

        return ListingsSyncStatsDTO(
            feed_dates={"used": feed.used.date, "legend": feed.legend.date},
            upserted=len(payloads),
            marked_sold_out=len(absent_car_uuids),
            skipped_unknown_car_ids=skipped_unknown_car_ids,
        )
