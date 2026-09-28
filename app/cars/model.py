from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.car_listings.model import CarListing
    from app.manufacturers.model import Manufacturer


class CarGroup(StrEnum):
    GR_1 = "1"
    GR_2 = "2"
    GR_3 = "3"
    GR_4 = "4"
    GR_B = "B"
    GR_C = "C"
    GR_N = "N"
    GR_X = "X"


class DriveTrain(StrEnum):
    FF = "FF"
    FR = "FR"
    RR = "RR"
    MR = "MR"
    AWD = "4WD"


class Aspiration(StrEnum):
    EV = "EV (Electric Vehicle)"
    NA = "NA (Naturally Aspirated)"
    SC = "SC (Supercharger)"
    TC = "TC (Turbocharger)"
    TC_SC = "TC + SC"


class Car(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "cars"

    manufacturer_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey(
            "manufacturers.id",
            ondelete="RESTRICT",
        ),
        name="manufacturer_id",
    )
    manufacturer: Mapped["Manufacturer"] = relationship(
        back_populates="car_list",
        lazy="raise",
    )

    listing: Mapped["CarListing | None"] = relationship(
        back_populates="car",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    external_id: Mapped[int] = mapped_column(unique=True)
    model: Mapped[str]
    tagline: Mapped[str] = mapped_column(default="")
    thumbnail_url: Mapped[str]
    details_url: Mapped[str]
    description: Mapped[str] = mapped_column(sa.Text())
    country: Mapped[str] = mapped_column(
        name="country",
        index=True,
    )
    pp: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    engines: Mapped[int] = mapped_column(default=1)
    displacement: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    max_power: Mapped[str | None]
    max_torque: Mapped[str | None]
    group: Mapped[CarGroup | None] = mapped_column(
        sa.Enum(
            CarGroup,
            name="car_group",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
        index=True,
    )
    drivetrain: Mapped[DriveTrain | None] = mapped_column(
        sa.Enum(
            DriveTrain,
            name="drivetrain",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
        index=True,
    )
    aspiration: Mapped[Aspiration | None] = mapped_column(
        sa.Enum(
            Aspiration,
            name="aspiration",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
        index=True,
    )

    weight: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    length: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    width: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    height: Mapped[Decimal | None] = mapped_column(sa.Numeric(10, 2))
    price: Mapped[int | None]
