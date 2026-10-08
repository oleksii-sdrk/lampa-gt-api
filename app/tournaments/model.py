from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin
from app.core.models.utils import enum_column
from app.tournaments.enums import (
    DamageLevel,
    SlipstreamLevel,
    TournamentStatus,
)

# Unnamed in the migration, so this is the name Postgres generated.
TOURNAMENT_ORGANIZER_FK = "tournaments_organizer_id_fkey"

if TYPE_CHECKING:
    from app.cars.model import Car
    from app.tournament_stages.model import TournamentStage
    from app.user_profiles.model import UserProfile


class Tournament(TimestampMixin, UUIDPKMixin, Base):
    """A standard tournament ("турнір") made of stages.

    Start and end dates are not stored: they are derived from the stages.
    The assistants, damage, slipstream and BoP settings apply to the whole
    tournament. The only restriction is a list of banned cars; the rest is
    set per stage and session.
    """

    __tablename__ = "tournaments"
    __table_args__ = (
        sa.CheckConstraint(
            "max_pilots BETWEEN 1 AND 16",
            name="ck_tournaments_max_pilots_valid",
        ),
        # A reason is stored if and only if the tournament is cancelled.
        sa.CheckConstraint(
            f"(status = '{TournamentStatus.CANCELLED.value}') "
            "= (cancel_reason IS NOT NULL)",
            name="ck_tournaments_cancel_reason_iff_cancelled",
        ),
        # NULL passes `char_length(x) > 0`, so nullable columns need no extra guard.
        sa.CheckConstraint(
            "char_length(title) > 0",
            name="ck_tournaments_title_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(community_name) > 0",
            name="ck_tournaments_community_name_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(community_url) > 0",
            name="ck_tournaments_community_url_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(cover_image_url) > 0",
            name="ck_tournaments_cover_image_url_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(description_md) > 0",
            name="ck_tournaments_description_md_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(regulation_md) > 0",
            name="ck_tournaments_regulation_md_not_empty",
        ),
        sa.CheckConstraint(
            "char_length(cancel_reason) > 0",
            name="ck_tournaments_cancel_reason_not_empty",
        ),
    )

    title: Mapped[str]
    community_name: Mapped[str | None]
    community_url: Mapped[str | None]
    cover_image_url: Mapped[str | None]
    max_pilots: Mapped[int] = mapped_column(server_default=sa.text("16"))

    description_md: Mapped[str | None] = mapped_column(sa.Text)
    regulation_md: Mapped[str | None] = mapped_column(sa.Text)

    is_bop_enabled: Mapped[bool] = mapped_column(server_default=sa.true())
    is_tuning_allowed: Mapped[bool] = mapped_column(server_default=sa.false())
    is_nitro_allowed: Mapped[bool] = mapped_column(server_default=sa.false())
    is_swap_allowed: Mapped[bool] = mapped_column(server_default=sa.false())

    is_abs_allowed: Mapped[bool] = mapped_column(server_default=sa.true())
    is_tcs_allowed: Mapped[bool] = mapped_column(server_default=sa.true())
    is_driving_line_allowed: Mapped[bool] = mapped_column(
        server_default=sa.true()
    )
    is_asm_allowed: Mapped[bool] = mapped_column(server_default=sa.false())
    is_countersteer_allowed: Mapped[bool] = mapped_column(
        server_default=sa.false()
    )
    is_auto_drive_allowed: Mapped[bool] = mapped_column(
        server_default=sa.false()
    )

    damage_level: Mapped[DamageLevel] = mapped_column(
        enum_column(DamageLevel, "damage_level"),
        server_default=DamageLevel.HEAVY.value,
    )
    slipstream_level: Mapped[SlipstreamLevel] = mapped_column(
        enum_column(SlipstreamLevel, "slipstream_level"),
        server_default=SlipstreamLevel.REALISTIC.value,
    )
    # Cars removed from the pool for every stage, e.g. the unbalanced ones.
    # A plain array without a FK: the list is tiny and read together with the row.
    banned_car_ids: Mapped[list[UUID]] = mapped_column(
        pg.ARRAY(sa.Uuid), server_default=sa.text("'{}'")
    )
    # Read-only view of `banned_car_ids`: write through the array. One-directional,
    # a car does not know which tournaments ban it. The order is not guaranteed.
    banned_cars: Mapped[list[Car]] = relationship(
        primaryjoin="Car.id == any_(foreign(Tournament.banned_car_ids))",
        viewonly=True,
        uselist=True,
        lazy="raise",
    )

    status: Mapped[TournamentStatus] = mapped_column(
        enum_column(TournamentStatus, "tournament_status"),
        server_default=TournamentStatus.DRAFT.value,
        index=True,
    )
    cancel_reason: Mapped[str | None] = mapped_column(sa.Text)

    organizer_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("user_profiles.user_id", ondelete="RESTRICT"), index=True
    )
    organizer: Mapped[UserProfile] = relationship(lazy="raise")

    stages: Mapped[list[TournamentStage]] = relationship(
        back_populates="tournament",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="TournamentStage.starts_at",
    )
    participants: Mapped[list[UserProfile]] = relationship(
        secondary="tournament_participants",
        viewonly=True,
        lazy="raise",
        order_by="TournamentParticipant.created_at",
    )
