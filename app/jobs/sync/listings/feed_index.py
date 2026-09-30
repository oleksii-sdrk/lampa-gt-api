from pydantic import ValidationError

from app.car_listings.model import ListingDealership, ListingStatus
from app.jobs.exceptions import UpstreamError
from app.jobs.sync.listings.schemas import (
    FeedListingEntryDTO,
    RawListingCarDTO,
    RawListingsFeedDTO,
)
from app.jobs.upstream import summarize_validation_error

_LISTING_STATUS_VALUES = {member.value for member in ListingStatus}


def _section_key_to_dealership(section: str) -> ListingDealership:
    return (
        ListingDealership.LEGENDARY if section == "legend" else ListingDealership.USED
    )


def _to_feed_listing_entry(
    car: RawListingCarDTO, dealership: ListingDealership
) -> FeedListingEntryDTO:
    if car.state not in _LISTING_STATUS_VALUES:
        raise UpstreamError(
            f'Unsupported listing state "{car.state}" for car {car.carid}'
        )

    try:
        return FeedListingEntryDTO(
            car_id=int(car.carid),
            dealership=dealership,
            status=ListingStatus(car.state),
            estimate_days=int(car.estimatedays),
            price=int(car.credits),
            is_new=car.new,
        )
    except (ValueError, ValidationError) as err:
        detail = (
            summarize_validation_error(err)
            if isinstance(err, ValidationError)
            else str(err)
        )
        raise UpstreamError(
            f"Invalid listing for car {car.carid} in the listings feed: {detail}"
        ) from err


def is_permanent_stock(entry: FeedListingEntryDTO) -> bool:
    return entry.estimate_days == -2


def feed_entry_key(dealership: ListingDealership, car_id: int) -> str:
    return f"{dealership.value}:{car_id}"


def index_feed_entries(feed: RawListingsFeedDTO) -> dict[str, FeedListingEntryDTO]:
    entries: dict[str, FeedListingEntryDTO] = {}
    sections = (("used", feed.used.cars), ("legend", feed.legend.cars))

    for section, cars in sections:
        dealership = _section_key_to_dealership(section)
        for car in cars:
            entry = _to_feed_listing_entry(car, dealership)
            entries[feed_entry_key(dealership, entry.car_id)] = entry

    return entries
