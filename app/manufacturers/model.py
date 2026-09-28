from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.cars.model import Car


class Manufacturer(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "manufacturers"

    external_id: Mapped[int] = mapped_column(unique=True)
    brand: Mapped[str] = mapped_column(unique=True, index=True)
    logo_url: Mapped[str] = mapped_column(unique=True)
    car_list: Mapped[list["Car"]] = relationship(
        back_populates="manufacturer",
        lazy="raise",
    )
