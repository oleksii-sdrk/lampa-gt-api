from datetime import datetime

from pydantic import BaseModel, ConfigDict, PositiveInt

from app.car_listings.enums import ListingDealership, ListingStatus

# --- Raw wire shapes ---------------------------------------------------
# 1:1 port of gt7-listings/types.ts's zod schemas. extra="allow" mirrors
# zod's .passthrough().


class RawEngineSwapDTO(BaseModel):
    model_config = ConfigDict(extra="allow")

    carid: str
    manufacturer: str
    region: str
    name: str
    enginename: str


class RawRewardCarDTO(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str
    name: str
    requirement: str | None = None


class RawListingCarDTO(BaseModel):
    model_config = ConfigDict(extra="allow")

    carid: str
    manufacturer: str
    region: str
    name: str
    credits: float
    state: str
    estimatedays: float
    maxestimatedays: float
    new: bool
    rewardcar: RawRewardCarDTO | None = None
    engineswap: RawEngineSwapDTO | None = None
    lotterycar: str | None = None
    trophycar: object | None = None


class RawListingSectionDTO(BaseModel):
    model_config = ConfigDict(extra="allow")

    date: str
    cars: list[RawListingCarDTO]


class RawListingsFeedDTO(BaseModel):
    model_config = ConfigDict(extra="allow")

    updatetimestamp: str
    used: RawListingSectionDTO
    legend: RawListingSectionDTO


# --- Internal (non-wire) shapes -----------------------------------------
# Only the subset of transition-types.ts/sync-plan.ts actually used by the
# sync path -- classify-transitions.ts and friends are out of scope.


class FeedListingEntryDTO(BaseModel):
    car_id: int
    dealership: ListingDealership
    status: ListingStatus
    estimate_days: int
    price: PositiveInt
    is_new: bool


class ExistingVisibleListingDTO(BaseModel):
    """car_id here is in EXTERNAL id space, not the DB UUID -- the service
    resolves both directions before/after this shape is used, exactly like
    ExistingVisibleListing in sync-plan.ts."""

    car_id: int
    dealership: ListingDealership
    status: ListingStatus
    estimate_days: int | None
    price: int
    price_in_brands_central: int | None
    is_new: bool
    last_seen_at: datetime
    synced_at: datetime


class PlannedListingUpsertDTO(BaseModel):
    car_id: int
    dealership: ListingDealership
    status: ListingStatus
    estimate_days: int
    price: PositiveInt
    is_new: bool
    last_seen_at: datetime
    synced_at: datetime


class ListingsSyncPlanDTO(BaseModel):
    upserts: list[PlannedListingUpsertDTO]
    absent_car_ids: list[int]


class ListingsSyncStatsDTO(BaseModel):
    feed_dates: dict[str, str]
    upserted: int
    marked_sold_out: int
    skipped_unknown_car_ids: list[int]
