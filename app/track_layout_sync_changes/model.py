from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, CreatedAtMixin, UUIDPKMixin
from app.core.models.utils import enum_column
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind

if TYPE_CHECKING:
    from app.track_layouts.model import TrackLayout


class TrackLayoutSyncChange(CreatedAtMixin, UUIDPKMixin, Base):
    """What the GT7 track list says about a layout, where that differs from
    the stored one. The track sync rebuilds the whole table; the admin
    approves a change into `track_layouts` or rejects it, and either way the
    row goes.

    Every kind but `archive` carries GT7's whole snapshot of the layout, not
    only the changed fields: approving applies the snapshot, and what changed
    is worked out against the stored layout when it is read."""

    __tablename__ = "track_layout_sync_changes"
    __table_args__ = (
        # A new layout has nothing to point at yet.
        sa.CheckConstraint(
            "(kind = 'create') = (track_layout_id IS NULL)",
            name="ck_track_layout_sync_changes_track_layout_id_matches_kind",
        ),
        sa.CheckConstraint(
            "kind = 'archive' OR ("
            "track_external_id IS NOT NULL"
            " AND name IS NOT NULL"
            " AND length_m IS NOT NULL"
            " AND straight_m IS NOT NULL"
            " AND elevation_gap_m IS NOT NULL"
            " AND corner_count IS NOT NULL)",
            name="ck_track_layout_sync_changes_snapshot_unless_archive",
        ),
    )

    kind: Mapped[TrackLayoutSyncChangeKind] = mapped_column(
        enum_column(TrackLayoutSyncChangeKind, "track_layout_sync_change_kind")
    )
    track_layout_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey("track_layouts.id", ondelete="CASCADE"), unique=True
    )
    track_layout: Mapped[TrackLayout | None] = relationship(lazy="raise")

    external_id: Mapped[str] = mapped_column(sa.Text, unique=True)
    # The track as GT7 knows it: a new one is not stored yet.
    track_external_id: Mapped[str | None] = mapped_column(sa.Text)
    # A suggestion; only a new layout takes it, a stored one keeps its own.
    name: Mapped[str | None] = mapped_column(sa.Text)
    length_m: Mapped[int | None]
    straight_m: Mapped[float | None] = mapped_column(sa.Double)
    elevation_gap_m: Mapped[float | None] = mapped_column(sa.Double)
    corner_count: Mapped[int | None]
