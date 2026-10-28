from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import (
    Base,
    TimestampMixin,
    UUIDPKMixin,
)
from app.core.models.utils import enum_column
from app.core.storage.catalog import catalog_image_url
from app.tracks.enums import TrackCountry

if TYPE_CHECKING:
    from app.track_layouts.model import TrackLayout


class Track(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "tracks"
    __table_args__ = (
        sa.CheckConstraint(
            "char_length(btrim(name)) > 0", name="ck_tracks_name_not_blank"
        ),
    )

    # GT7's id of the track, six hex digits.
    external_id: Mapped[str] = mapped_column(sa.Text, unique=True)
    name: Mapped[str] = mapped_column(sa.Text)
    country: Mapped[TrackCountry] = mapped_column(
        enum_column(TrackCountry, "track_country"), index=True
    )
    # Whether the bucket has the track's logo.
    has_logo: Mapped[bool] = mapped_column(server_default=sa.false())

    layouts: Mapped[list[TrackLayout]] = relationship(
        back_populates="track",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @property
    def logo_url(self) -> str | None:
        if not self.has_logo:
            return None

        return catalog_image_url(
            f"tracks/{self.external_id}.png", self.updated_at
        )
