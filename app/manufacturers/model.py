from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.models.base import (
    Base,
    TimestampMixin,
    UUIDPKMixin,
)
from app.manufacturers.enums import COUNTRY_TO_REGION, Country, Region

if TYPE_CHECKING:
    from app.cars.model import Car


class Manufacturer(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "manufacturers"

    brand: Mapped[str] = mapped_column(sa.Text(), unique=True)
    logo_url: Mapped[str] = mapped_column(sa.Text(), unique=True)
    country: Mapped[Country] = mapped_column(
        sa.Enum(
            Country,
            name="manufacturer_country",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
        index=True,
    )
    region: Mapped[Region] = mapped_column(
        sa.Enum(
            Region,
            name="manufacturer_region",
            create_type=False,
            values_callable=lambda e: [m.value for m in e],
        ),
        index=True,
    )
    # The database deletes the cars (ON DELETE CASCADE); without
    # passive_deletes the ORM would first try to null their manufacturer_id.
    cars: Mapped[list[Car]] = relationship(
        back_populates="manufacturer", lazy="raise", passive_deletes=True
    )

    @validates("country")
    def _sync_region(self, _key: str, country: Country) -> Country:
        # region is derived from country and is never set on its own.
        self.region = COUNTRY_TO_REGION[country]
        return country
