from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.cars.derived import (
    car_category,
    car_details_url,
)
from app.cars.enums import Aspiration, CarCategory, CarGroup, DriveTrain
from app.core.models.base import (
    ArchivableMixin,
    Base,
    TimestampMixin,
    UUIDPKMixin,
)
from app.core.storage.catalog import catalog_image_url

if TYPE_CHECKING:
    from app.car_listings.model import CarListing
    from app.manufacturers.model import Manufacturer

# The name Postgres gives the unique constraint of `external_id`.
EXTERNAL_ID_UNIQUE = "cars_external_id_key"


class Car(ArchivableMixin, TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "cars"
    __table_args__ = (
        # an rpm only makes sense next to its value; a value may lack its rpm.
        sa.CheckConstraint(
            "hp_power_rpm IS NULL OR hp_power IS NOT NULL",
            name="ck_cars_hp_power_rpm_needs_value",
        ),
        sa.CheckConstraint(
            "max_torque_rpm IS NULL OR max_torque IS NOT NULL",
            name="ck_cars_max_torque_rpm_needs_value",
        ),
    )

    # A manufacturer takes its cars with it; a car used in a tournament still
    # blocks that (tournament_stage_sessions.required_car_id is RESTRICT).
    manufacturer_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey(
            "manufacturers.id",
            ondelete="CASCADE",
        ),
        name="manufacturer_id",
    )
    # Every car view carries its manufacturer, so it is always loaded with the car.
    manufacturer: Mapped[Manufacturer] = relationship(
        back_populates="cars", lazy="joined"
    )

    listing: Mapped[CarListing | None] = relationship(
        back_populates="car",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    external_id: Mapped[int] = mapped_column(unique=True)
    model: Mapped[str] = mapped_column(sa.Text())
    pp: Mapped[float] = mapped_column(sa.Double)
    displacement: Mapped[int | None]
    # metric hp
    hp_power: Mapped[int | None]
    hp_power_rpm: Mapped[int | None]
    # N·m
    max_torque: Mapped[float | None] = mapped_column(sa.Double)
    max_torque_rpm: Mapped[int | None]
    # Vision Gran Turismo: a category of its own, whatever its group.
    is_vgt: Mapped[bool] = mapped_column(server_default=sa.false())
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

    weight: Mapped[int | None]
    length: Mapped[int | None]
    width: Mapped[int | None]
    height: Mapped[int | None]
    price: Mapped[int | None]
    # Whether the bucket has the car's image.
    has_image: Mapped[bool] = mapped_column(server_default=sa.false())

    @property
    def category(self) -> CarCategory:
        return car_category(self.group, self.is_vgt)

    @property
    def details_url(self) -> str:
        return car_details_url(self.external_id)

    @property
    def thumbnail_url(self) -> str | None:
        if not self.has_image:
            return None

        return catalog_image_url(
            f"cars/{self.external_id}.png", self.updated_at
        )
