from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base

if TYPE_CHECKING:
    from app.cars.model import Car


class ListingDealership(StrEnum):
    USED = "used"
    LEGENDARY = "legendary"


class ListingStatus(StrEnum):
    NORMAL = "normal"
    LIMITED = "limited"
    SOLDOUT = "soldout"


class CarListing(Base):
    __tablename__ = "car_listings"

    car_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("cars.id", ondelete="CASCADE"),
        primary_key=True,
    )
    car: Mapped["Car"] = relationship(back_populates="listing", lazy="raise")

    dealership: Mapped[ListingDealership] = mapped_column(
        sa.Enum(
            ListingDealership,
            name="dealership",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
    )
    status: Mapped[ListingStatus] = mapped_column(
        sa.Enum(
            ListingStatus,
            name="status",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
    )
    estimate_days: Mapped[int | None]
    price: Mapped[int]
    price_in_brands_central: Mapped[int | None]
    is_new: Mapped[bool] = mapped_column(default=False)
    last_seen_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
    synced_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
