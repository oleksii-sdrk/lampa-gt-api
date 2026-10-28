import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models.base import Base, CreatedAtMixin, UUIDPKMixin
from app.core.models.utils import enum_column
from app.tracks.enums import TrackCountry


class TrackSyncChange(CreatedAtMixin, UUIDPKMixin, Base):
    """A track the GT7 track list has and `tracks` does not. The track sync
    rebuilds the whole table; the admin approves a change into `tracks` or
    rejects it, and either way the row goes.

    A stored track is never changed by the sync: its name is the admin's,
    and whether it is archived follows from its layouts."""

    __tablename__ = "track_sync_changes"

    # GT7's values.
    external_id: Mapped[str] = mapped_column(sa.Text, unique=True)
    # A suggestion the admin approves or changes.
    name: Mapped[str] = mapped_column(sa.Text)
    # None for a country the enum does not have yet; the admin gives one.
    country: Mapped[TrackCountry | None] = mapped_column(
        enum_column(TrackCountry, "track_country")
    )
    # GT7's logo as the sync found it; its URL changes with the site's
    # builds. None when the site names none.
    logo_url: Mapped[str | None] = mapped_column(sa.Text)
