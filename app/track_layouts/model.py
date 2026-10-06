from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import ArchivableMixin, Base, TimestampMixin, UUIDPKMixin
from app.track_layouts.enums import TimeAtStart

if TYPE_CHECKING:
    from app.tracks.model import Track


class TrackLayout(ArchivableMixin, TimestampMixin, UUIDPKMixin, Base):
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
        sa.CheckConstraint(
            "elevation_gap_m >= 0", name="ck_track_layouts_elevation_gap_m_not_negative"
        ),
        sa.CheckConstraint(
            "corner_count > 0", name="ck_track_layouts_corner_count_positive"
        ),
        sa.CheckConstraint(
            "time_at_start <@ ARRAY["
            + ", ".join(f"'{m.value}'" for m in TimeAtStart)
            + "]::text[]",
            name="ck_track_layouts_time_at_start_valid",
        ),
    )

    track_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("tracks.id", ondelete="CASCADE"),
        index=True,
    )
    track: Mapped["Track"] = relationship(back_populates="layouts", lazy="raise")
    external_id: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    full_name: Mapped[str]
    length_m: Mapped[int]
    straight_m: Mapped[float] = mapped_column(sa.Double)
    elevation_gap_m: Mapped[float] = mapped_column(sa.Double)
    corner_count: Mapped[int]
    has_rain: Mapped[bool] = mapped_column(server_default=sa.false())
    has_night: Mapped[bool] = mapped_column(server_default=sa.false())
    weather_slot_duration: Mapped[int] = mapped_column(server_default=sa.text("0"))
    time_at_start: Mapped[list[str]] = mapped_column(
        pg.ARRAY(sa.Text),
        server_default=sa.text("'{}'"),
    )
