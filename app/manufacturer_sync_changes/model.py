from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, CreatedAtMixin, UUIDPKMixin
from app.core.models.utils import enum_column
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind
from app.manufacturers.derived import gt7_manufacturer_logo_url
from app.manufacturers.enums import COUNTRY_TO_REGION, Country, Region

if TYPE_CHECKING:
    from app.manufacturers.model import Manufacturer


class ManufacturerSyncChange(CreatedAtMixin, UUIDPKMixin, Base):
    """What the GT7 catalog says about a manufacturer, where that differs from
    the stored one. The catalog sync rebuilds the whole table; the admin
    approves a change into `manufacturers` or rejects it, and either way the
    row goes."""

    __tablename__ = "manufacturer_sync_changes"
    __table_args__ = (
        # A new manufacturer has nothing to point at yet.
        sa.CheckConstraint(
            "(kind = 'create') = (manufacturer_id IS NULL)",
            name="ck_manufacturer_sync_changes_manufacturer_id_matches_kind",
        ),
    )

    kind: Mapped[ManufacturerSyncChangeKind] = mapped_column(
        enum_column(
            ManufacturerSyncChangeKind, "manufacturer_sync_change_kind"
        )
    )
    manufacturer_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey("manufacturers.id", ondelete="CASCADE"), unique=True
    )
    manufacturer: Mapped[Manufacturer | None] = relationship(lazy="raise")

    # GT7's values; region follows from the country on approval.
    external_id: Mapped[int] = mapped_column(unique=True)
    brand: Mapped[str] = mapped_column(sa.Text)
    # GT7 has no country for some manufacturers; the admin gives one then.
    country: Mapped[Country | None] = mapped_column(
        enum_column(Country, "manufacturer_country")
    )

    # What the manufacturer derives from GT7's values, so a new one can be
    # shown as a stored one is; no region without a country.
    @property
    def region(self) -> Region | None:
        return (
            None if self.country is None else COUNTRY_TO_REGION[self.country]
        )

    @property
    def logo_url(self) -> str:
        return gt7_manufacturer_logo_url(self.external_id)
