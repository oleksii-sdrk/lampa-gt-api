from typing import TYPE_CHECKING
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models.base import Base, TimestampMixin, UUIDPKMixin
from app.core.models.utils import enum_column, text_array_literal
from app.tournament_stage_sessions.enums import (
    DurationKind,
    PenaltyKind,
    StartType,
    TyreClass,
    TyreCompound,
)
from app.track_layouts.enums import TimeAtStart

if TYPE_CHECKING:
    from app.cars.model import Car
    from app.tournament_stages.model import TournamentStage
    from app.track_layouts.model import TrackLayout

SESSION_ORDER_UNIQUE = "uq_tournament_stage_sessions_stage_id_session_order"


class TournamentStageSession(TimestampMixin, UUIDPKMixin, Base):
    """One race or qualifying session ("заїзд") of a tournament stage."""

    __tablename__ = "tournament_stage_sessions"
    __table_args__ = (
        # Deferrable but IMMEDIATE by default: a plain insert/update fails at once.
        # A bulk reorder runs `SET CONSTRAINTS ... DEFERRED` for its own transaction
        # so that sessions can swap their order.
        sa.UniqueConstraint(
            "stage_id",
            "session_order",
            name=SESSION_ORDER_UNIQUE,
            deferrable=True,
            initially="IMMEDIATE",
        ),
        sa.CheckConstraint(
            "session_order >= 1",
            name="ck_tournament_stage_sessions_session_order_positive",
        ),
        sa.CheckConstraint(
            "duration_value > 0",
            name="ck_tournament_stage_sessions_duration_value_positive",
        ),
        # Qualifying is always timed, never a lap race.
        sa.CheckConstraint(
            "NOT is_qualifier OR duration_kind = 'minute'",
            name="ck_tournament_stage_sessions_qualifier_is_timed",
        ),
        sa.CheckConstraint(
            "cardinality(allowed_tyre_compounds) >= 1",
            name="ck_tournament_stage_sessions_allowed_tyre_compounds_not_empty",
        ),
        sa.CheckConstraint(
            f"allowed_tyre_compounds <@ {text_array_literal(TyreCompound)}",
            name="ck_tournament_stage_sessions_allowed_tyre_compounds_valid",
        ),
        sa.CheckConstraint(
            f"required_tyre_compounds <@ {text_array_literal(TyreCompound)}",
            name="ck_tournament_stage_sessions_required_tyre_compounds_valid",
        ),
        sa.CheckConstraint(
            "required_tyre_compounds <@ allowed_tyre_compounds",
            name="ck_tournament_stage_sessions_required_within_allowed_compounds",
        ),
        sa.CheckConstraint(
            "min_pit_stops >= 0",
            name="ck_tournament_stage_sessions_min_pit_stops_not_negative",
        ),
        sa.CheckConstraint(
            "fuel_consumption_rate IS NULL OR fuel_consumption_rate > 0",
            name="ck_tournament_stage_sessions_fuel_consumption_rate_positive",
        ),
        sa.CheckConstraint(
            "tyre_wear_rate > 0",
            name="ck_tournament_stage_sessions_tyre_wear_rate_positive",
        ),
        sa.CheckConstraint(
            "time_progression_rate > 0",
            name="ck_tournament_stage_sessions_time_progression_rate_positive",
        ),
        sa.CheckConstraint(
            "refuel_speed IS NULL OR refuel_speed > 0",
            name="ck_tournament_stage_sessions_refuel_speed_positive",
        ),
        # Refuelling only makes sense when fuel is consumed, and is required then.
        sa.CheckConstraint(
            "(fuel_consumption_rate IS NULL) = (refuel_speed IS NULL)",
            name="ck_tournament_stage_sessions_refuel_speed_iff_fuel_consumption",
        ),
        sa.CheckConstraint(
            "start_fuel IS NULL OR start_fuel > 0",
            name="ck_tournament_stage_sessions_start_fuel_positive",
        ),
        sa.CheckConstraint(
            "start_time IN (" + ", ".join(f"'{m.value}'" for m in TimeAtStart) + ")",
            name="ck_tournament_stage_sessions_start_time_valid",
        ),
    )

    stage_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("tournament_stages.id", ondelete="CASCADE"),
        index=True,
    )
    stage: Mapped["TournamentStage"] = relationship(
        back_populates="sessions",
        lazy="raise",
    )
    session_order: Mapped[int]
    is_qualifier: Mapped[bool] = mapped_column(server_default=sa.false())

    track_layout_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("track_layouts.id", ondelete="RESTRICT"),
        index=True,
    )
    track_layout: Mapped["TrackLayout"] = relationship(lazy="raise")
    required_car_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey("cars.id", ondelete="RESTRICT"),
        index=True,
    )
    required_car: Mapped["Car | None"] = relationship(lazy="raise")
    duration_kind: Mapped[DurationKind] = mapped_column(
        enum_column(DurationKind, "duration_kind"),
    )
    duration_value: Mapped[int]

    tyre_class: Mapped[TyreClass] = mapped_column(
        enum_column(TyreClass, "tyre_class"),
    )
    allowed_tyre_compounds: Mapped[list[str]] = mapped_column(pg.ARRAY(sa.Text))
    required_tyre_compounds: Mapped[list[str]] = mapped_column(
        pg.ARRAY(sa.Text),
        server_default=sa.text("'{}'"),
    )
    min_pit_stops: Mapped[int] = mapped_column(server_default=sa.text("0"))

    # NULL means fuel is not consumed and there is no refuelling.
    fuel_consumption_rate: Mapped[int | None]
    tyre_wear_rate: Mapped[int]
    time_progression_rate: Mapped[int]
    refuel_speed: Mapped[int | None]

    start_type: Mapped[StartType | None] = mapped_column(
        enum_column(StartType, "start_type"),
    )
    start_fuel: Mapped[int | None]
    start_time: Mapped[str] = mapped_column(sa.Text)

    wall_collision_penalty: Mapped[PenaltyKind] = mapped_column(
        enum_column(PenaltyKind, "penalty_kind"),
        server_default=PenaltyKind.OFF.value,
    )
    track_limits_penalty: Mapped[PenaltyKind] = mapped_column(
        enum_column(PenaltyKind, "penalty_kind"),
        server_default=PenaltyKind.WEAK.value,
    )
    opponent_collision_penalty: Mapped[PenaltyKind] = mapped_column(
        enum_column(PenaltyKind, "penalty_kind"),
        server_default=PenaltyKind.OFF.value,
    )
    pitlane_penalty: Mapped[bool] = mapped_column(server_default=sa.true())
    flag_rules: Mapped[bool] = mapped_column(server_default=sa.true())
