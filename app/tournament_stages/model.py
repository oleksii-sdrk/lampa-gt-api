from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.cars.enums import CarGroup
from app.core.models.base import Base, TimestampMixin, UUIDPKMixin
from app.core.models.utils import enum_column, text_array_literal
from app.manufacturers.enums import Country, Region

if TYPE_CHECKING:
    from app.tournament_participants.model import TournamentStageParticipant
    from app.tournament_stage_sessions.model import TournamentStageSession
    from app.tournaments.model import Tournament

START_TIME_UNIQUE = "uq_tournament_stages_tournament_id_starts_at"


class TournamentStage(TimestampMixin, UUIDPKMixin, Base):
    """One stage ("етап") of a tournament, made of sessions ("заїзди").

    The stage number is not stored: stages are ordered by `starts_at`.
    All restrictions are optional; an unset one means "not restricted".
    """

    __tablename__ = "tournament_stages"
    __table_args__ = (
        # Deferrable but IMMEDIATE by default: a plain insert/update fails at once.
        # A bulk reorder runs `SET CONSTRAINTS ... DEFERRED` for its own transaction
        # so that stages can swap their start times.
        sa.UniqueConstraint(
            "tournament_id",
            "starts_at",
            name=START_TIME_UNIQUE,
            deferrable=True,
            initially="IMMEDIATE",
        ),
        sa.UniqueConstraint(
            "id",
            "tournament_id",
            name="uq_tournament_stages_id_tournament_id",
        ),
        sa.CheckConstraint(
            "allowed_region IS NULL OR allowed_country IS NULL",
            name="ck_tournament_stages_allowed_region_or_country",
        ),
        sa.CheckConstraint(
            f"allowed_groups <@ {text_array_literal(CarGroup)}",
            name="ck_tournament_stages_allowed_groups_valid",
        ),
        # 0 means "no limit".
        sa.CheckConstraint(
            "max_pp >= 0",
            name="ck_tournament_stages_max_pp_not_negative",
        ),
        sa.CheckConstraint(
            "max_hp_power >= 0",
            name="ck_tournament_stages_max_hp_power_not_negative",
        ),
        sa.CheckConstraint(
            "min_weight >= 0",
            name="ck_tournament_stages_min_weight_not_negative",
        ),
    )

    starts_at: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True))
    title: Mapped[str | None] = mapped_column(sa.Text)
    description_md: Mapped[str | None] = mapped_column(sa.Text)

    # Origin of the cars: one region or one country, not both.
    allowed_region: Mapped[Region | None] = mapped_column(
        enum_column(Region, "manufacturer_region")
    )
    allowed_country: Mapped[Country | None] = mapped_column(
        enum_column(Country, "manufacturer_country")
    )

    allowed_groups: Mapped[list[str]] = mapped_column(
        pg.ARRAY(sa.Text), server_default=sa.text("'{}'")
    )
    max_pp: Mapped[float] = mapped_column(
        sa.Double, server_default=sa.text("0")
    )
    max_hp_power: Mapped[int] = mapped_column(server_default=sa.text("0"))
    min_weight: Mapped[int] = mapped_column(server_default=sa.text("0"))

    sessions: Mapped[list[TournamentStageSession]] = relationship(
        back_populates="stage",
        lazy="raise",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="TournamentStageSession.session_order",
    )
    tournament_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("tournaments.id", ondelete="CASCADE"), index=True
    )
    tournament: Mapped[Tournament] = relationship(
        back_populates="stages", lazy="raise"
    )
    confirmed_participants: Mapped[list[TournamentStageParticipant]] = (
        relationship(
            viewonly=True,
            lazy="raise",
            order_by="[TournamentStageParticipant.created_at, TournamentStageParticipant.user_id]",
        )
    )

    @property
    def confirmed_participant_ids(self) -> list[UUID]:
        return [c.user_id for c in self.confirmed_participants]
