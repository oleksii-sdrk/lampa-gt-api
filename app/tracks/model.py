from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import (
    ArchivableMixin,
    Base,
    TimestampMixin,
    UUIDPKMixin,
)

if TYPE_CHECKING:
    from app.track_layouts.model import TrackLayout


class Track(ArchivableMixin, TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "tracks"
    __table_args__ = (
        sa.CheckConstraint(
            "char_length(btrim(external_id)) > 0",
            name="ck_tracks_external_id_not_blank",
        ),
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

    # GT7's base id (the `baseId` of its layouts), a 6-char hex string.
    external_id: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    country: Mapped[str] = mapped_column(index=True)
    thumbnail_url: Mapped[str]

    layouts: Mapped[list[TrackLayout]] = relationship(
        back_populates="track",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
