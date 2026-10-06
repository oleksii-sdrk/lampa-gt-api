from datetime import datetime
from uuid import UUID

from pydantic import NonNegativeInt, PositiveInt

from app.car_listings.enums import ListingDealership, ListingStatus
from app.core.schemas.base import BaseDTO, BasePatchDTO


class CarListingCoreDTO(BaseDTO):
    dealership: ListingDealership
    status: ListingStatus
    estimate_days: int | None = None
    price: PositiveInt
    price_in_brands_central: NonNegativeInt | None = None
    is_new: bool = False
    last_seen_at: datetime
    synced_at: datetime


class CarListingBaseDTO(CarListingCoreDTO):
    car_id: UUID


class CarListingCreateDTO(CarListingBaseDTO):
    pass


class CarListingReadDTO(CarListingBaseDTO):
    pass


class CarListingPublicDTO(CarListingCoreDTO):
    pass


class CarListingUpdateDTO(BasePatchDTO):
    nullable_fields = frozenset(
        {
            "estimate_days",
            "price_in_brands_central",
        }
    )

    dealership: ListingDealership | None = None
    status: ListingStatus | None = None
    estimate_days: int | None = None
    price: PositiveInt | None = None
    price_in_brands_central: NonNegativeInt | None = None
    is_new: bool | None = None
    last_seen_at: datetime | None = None
    synced_at: datetime | None = None
