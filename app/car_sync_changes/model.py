from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.car_sync_changes.enums import CarSyncChangeKind
from app.cars.derived import (
    car_category,
    car_details_url,
    gt7_car_thumbnail_url,
)
from app.cars.enums import Aspiration, CarCategory, CarGroup, DriveTrain
from app.core.models.base import Base, CreatedAtMixin, UUIDPKMixin
from app.core.models.utils import enum_column

if TYPE_CHECKING:
    from app.cars.model import Car


class CarSyncChange(CreatedAtMixin, UUIDPKMixin, Base):
    """What the GT7 catalog says about a car, where that differs from the
    stored one. The catalog sync rebuilds the whole table; the admin approves
    a change into `cars` or rejects it, and either way the row goes.

    Every kind but `archive` carries GT7's whole snapshot of the car's GT7
    fields, not only the changed ones: approving applies the snapshot, and
    what changed is worked out against the stored car when it is read."""

    __tablename__ = "car_sync_changes"
    __table_args__ = (
        # A new car has nothing to point at yet.
        sa.CheckConstraint(
            "(kind = 'create') = (car_id IS NULL)",
            name="ck_car_sync_changes_car_id_matches_kind",
        ),
        sa.CheckConstraint(
            "kind = 'archive' OR ("
            "manufacturer_external_id IS NOT NULL"
            " AND model IS NOT NULL"
            " AND pp IS NOT NULL"
            " AND is_vgt IS NOT NULL)",
            name="ck_car_sync_changes_snapshot_unless_archive",
        ),
        # The same rules as for a stored car.
        sa.CheckConstraint(
            "hp_power_rpm IS NULL OR hp_power IS NOT NULL",
            name="ck_car_sync_changes_hp_power_rpm_needs_value",
        ),
        sa.CheckConstraint(
            "max_torque_rpm IS NULL OR max_torque IS NOT NULL",
            name="ck_car_sync_changes_max_torque_rpm_needs_value",
        ),
    )

    kind: Mapped[CarSyncChangeKind] = mapped_column(
        enum_column(CarSyncChangeKind, "car_sync_change_kind")
    )
    car_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey("cars.id", ondelete="CASCADE"), unique=True
    )
    car: Mapped[Car | None] = relationship(lazy="raise")

    external_id: Mapped[int] = mapped_column(unique=True)
    # The manufacturer as GT7 knows it: a new one is not stored yet.
    manufacturer_external_id: Mapped[int | None]
    model: Mapped[str | None] = mapped_column(sa.Text)
    pp: Mapped[float | None] = mapped_column(sa.Double)
    group: Mapped[CarGroup | None] = mapped_column(
        enum_column(CarGroup, "car_group")
    )
    is_vgt: Mapped[bool | None]
    drivetrain: Mapped[DriveTrain | None] = mapped_column(
        enum_column(DriveTrain, "drivetrain")
    )
    aspiration: Mapped[Aspiration | None] = mapped_column(
        enum_column(Aspiration, "aspiration")
    )
    displacement: Mapped[int | None]
    hp_power: Mapped[int | None]
    hp_power_rpm: Mapped[int | None]
    max_torque: Mapped[float | None] = mapped_column(sa.Double)
    max_torque_rpm: Mapped[int | None]
    weight: Mapped[int | None]
    length: Mapped[int | None]
    width: Mapped[int | None]
    height: Mapped[int | None]

    # What the car derives from GT7's snapshot, so a new car can be shown as
    # a stored one is; no category without a snapshot (`archive`).
    @property
    def category(self) -> CarCategory | None:
        if self.is_vgt is None:
            return None

        return car_category(self.group, self.is_vgt)

    @property
    def details_url(self) -> str:
        return car_details_url(self.external_id)

    @property
    def thumbnail_url(self) -> str:
        return gt7_car_thumbnail_url(self.external_id)
