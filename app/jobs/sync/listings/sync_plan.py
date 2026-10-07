from datetime import datetime

from app.jobs.sync.listings.schemas import (
    ExistingVisibleListingDTO,
    FeedListingEntryDTO,
    ListingsSyncPlanDTO,
    PlannedListingUpsertDTO,
)


def plan_listings_sync(
    *,
    feed_entries: dict[str, FeedListingEntryDTO],
    existing_visible: list[ExistingVisibleListingDTO],
    synced_at: datetime,
) -> ListingsSyncPlanDTO:
    existing_by_car_id = {
        listing.car_id: listing for listing in existing_visible
    }
    today_car_ids: set[int] = set()

    upserts: list[PlannedListingUpsertDTO] = []
    for entry in feed_entries.values():
        today_car_ids.add(entry.car_id)
        existing = existing_by_car_id.get(entry.car_id)

        last_seen_at = (
            synced_at
            if entry.is_new
            else (existing.last_seen_at if existing else synced_at)
        )

        upserts.append(
            PlannedListingUpsertDTO(
                car_id=entry.car_id,
                dealership=entry.dealership,
                status=entry.status,
                estimate_days=entry.estimate_days,
                price=entry.price,
                is_new=entry.is_new,
                last_seen_at=last_seen_at,
                synced_at=synced_at,
            )
        )

    absent_car_ids = [
        listing.car_id
        for listing in existing_visible
        if listing.car_id not in today_car_ids
    ]

    return ListingsSyncPlanDTO(upserts=upserts, absent_car_ids=absent_car_ids)
