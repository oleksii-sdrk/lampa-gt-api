from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.tracks.model import Track


class TrackLayout(TimestampMixin, UUIDPKMixin, Base):
    __tablename__ = "track_layouts"
    __table_args__ = (
        sa.CheckConstraint(
            "char_length(btrim(external_id)) > 0",
            name="ck_track_layouts_external_id_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(name)) > 0", name="ck_track_layouts_name_not_blank"
        ),
        sa.CheckConstraint(
            "char_length(btrim(full_name)) > 0",
            name="ck_track_layouts_full_name_not_blank",
        ),
        sa.CheckConstraint("length_m > 0", name="ck_track_layouts_length_m_positive"),
        sa.CheckConstraint(
            "straight_m > 0", name="ck_track_layouts_straight_m_positive"
        ),
        # Flat tracks (9 of 121 at the time of writing) really do report 0.
        sa.CheckConstraint(
            "elevation_gap_m >= 0", name="ck_track_layouts_elevation_gap_m_not_negative"
        ),
        sa.CheckConstraint(
            "corner_count > 0", name="ck_track_layouts_corner_count_positive"
        ),
    )

    # Deleting a track deletes its layouts; deleting a layout leaves the track.
    track_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("tracks.id", ondelete="CASCADE"),
        index=True,
    )
    track: Mapped["Track"] = relationship(back_populates="layouts", lazy="raise")

    # GT7's layout id, a 6-char hex string.
    external_id: Mapped[str] = mapped_column(unique=True)
    # Short display name, derived from full_name on first insert and free to be
    # edited by hand afterwards -- a sync never overwrites it.
    name: Mapped[str]
    # GT7's `nameLong` as published.
    full_name: Mapped[str]
    length_m: Mapped[int]
    straight_m: Mapped[float] = mapped_column(sa.Double)
    elevation_gap_m: Mapped[float] = mapped_column(sa.Double)
    corner_count: Mapped[int]
