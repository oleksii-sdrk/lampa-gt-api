from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import (
    Base,
    TimestampMixin,
    UUIDPKMixin,
)

if TYPE_CHECKING:
    from app.track_layouts.model import TrackLayout


class Track(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "tracks"
    __table_args__ = (
        sa.CheckConstraint(
            "char_length(btrim(name)) > 0", name="ck_tracks_name_not_blank"
        ),
        sa.CheckConstraint(
            "char_length(btrim(country)) > 0",
            name="ck_tracks_country_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(thumbnail_url)) > 0",
            name="ck_tracks_thumbnail_url_not_blank",
        ),
    )

    # GT7's id of the track, six hex digits.
    external_id: Mapped[str] = mapped_column(sa.Text, unique=True)
    name: Mapped[str] = mapped_column(sa.Text)
    country: Mapped[str] = mapped_column(sa.Text, index=True)
    thumbnail_url: Mapped[str] = mapped_column(sa.Text)

    layouts: Mapped[list[TrackLayout]] = relationship(
        back_populates="track",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
