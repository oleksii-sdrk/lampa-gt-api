"""create tournaments, tournament_stages and stage_sessions

Revision ID: f8a2c4e6b1d3
Revises: e1b6c8d3a2f5
Create Date: 2026-10-05 18:21:18.805322

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f8a2c4e6b1d3"
down_revision: Union[str, Sequence[str], None] = "e1b6c8d3a2f5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _enum(name: str, *values: str) -> postgresql.ENUM:
    return postgresql.ENUM(*values, name=name, create_type=False)


# Created by this migration.
DAMAGE_LEVEL = _enum("damage_level", "off", "light", "heavy")
SLIPSTREAM_LEVEL = _enum("slipstream_level", "off", "weak", "realistic", "strong")
TOURNAMENT_STATUS = _enum(
    "tournament_status", "draft", "published", "completed", "cancelled"
)
DURATION_KIND = _enum("duration_kind", "lap", "minute")
TYRE_CLASS = _enum("tyre_class", "comfort", "sport", "racing")
START_TYPE = _enum("start_type", "grid", "grid_false_start_check", "rolling")
PENALTY_KIND = _enum("penalty_kind", "off", "weak", "strong")
NEW_ENUMS = (
    DAMAGE_LEVEL,
    SLIPSTREAM_LEVEL,
    TOURNAMENT_STATUS,
    DURATION_KIND,
    TYRE_CLASS,
    START_TYPE,
    PENALTY_KIND,
)

# Created by an earlier migration, shared with manufacturers.
MANUFACTURER_REGION = _enum("manufacturer_region", "Europe", "Asia", "America")
MANUFACTURER_COUNTRY = _enum(
    "manufacturer_country",
    "at",
    "cn",
    "cz",
    "de",
    "fr",
    "gb",
    "it",
    "jp",
    "kr",
    "se",
    "us",
)


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    for enum in NEW_ENUMS:
        enum.create(bind, checkfirst=True)

    op.create_table(
        "tournaments",
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("community_name", sa.String(), nullable=True),
        sa.Column("community_url", sa.String(), nullable=True),
        sa.Column("cover_image_url", sa.String(), nullable=True),
        sa.Column(
            "max_pilots", sa.Integer(), server_default=sa.text("16"), nullable=False
        ),
        sa.Column("description_md", sa.Text(), nullable=True),
        sa.Column("regulation_md", sa.Text(), nullable=True),
        sa.Column(
            "is_bop_enabled",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "is_tuning_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "is_nitro_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "is_swap_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "is_abs_allowed",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "is_tcs_allowed",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "is_driving_line_allowed",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "is_asm_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "is_countersteer_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "is_auto_drive_allowed",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("damage_level", DAMAGE_LEVEL, server_default="heavy", nullable=False),
        sa.Column(
            "slipstream_level",
            SLIPSTREAM_LEVEL,
            server_default="realistic",
            nullable=False,
        ),
        sa.Column(
            "banned_car_ids",
            postgresql.ARRAY(sa.Uuid()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column("status", TOURNAMENT_STATUS, server_default="draft", nullable=False),
        sa.Column("cancel_reason", sa.Text(), nullable=True),
        sa.Column("organizer_id", sa.UUID(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.CheckConstraint(
            "(status = 'cancelled') = (cancel_reason IS NOT NULL)",
            name="ck_tournaments_cancel_reason_iff_cancelled",
        ),
        sa.CheckConstraint(
            "char_length(cancel_reason) > 0",
            name="ck_tournaments_cancel_reason_not_empty",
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
            "char_length(title) > 0", name="ck_tournaments_title_not_empty"
        ),
        sa.CheckConstraint(
            "max_pilots BETWEEN 1 AND 16", name="ck_tournaments_max_pilots_valid"
        ),
        sa.ForeignKeyConstraint(
            ["organizer_id"], ["user_profiles.user_id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_tournaments_organizer_id"),
        "tournaments",
        ["organizer_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_tournaments_status"), "tournaments", ["status"], unique=False
    )
    op.create_table(
        "tournament_stages",
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("title", sa.String(), nullable=True),
        sa.Column("description_md", sa.Text(), nullable=True),
        sa.Column("allowed_region", MANUFACTURER_REGION, nullable=True),
        sa.Column("allowed_country", MANUFACTURER_COUNTRY, nullable=True),
        sa.Column(
            "allowed_groups",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column("max_pp", sa.Double(), server_default=sa.text("0"), nullable=False),
        sa.Column(
            "max_hp_power", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column(
            "min_weight", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("tournament_id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.CheckConstraint(
            "allowed_groups <@ ARRAY['1', '2', '3', '4', 'B', 'C', 'N', 'X']::text[]",
            name="ck_tournament_stages_allowed_groups_valid",
        ),
        sa.CheckConstraint(
            "allowed_region IS NULL OR allowed_country IS NULL",
            name="ck_tournament_stages_allowed_region_or_country",
        ),
        sa.CheckConstraint(
            "max_hp_power >= 0", name="ck_tournament_stages_max_hp_power_not_negative"
        ),
        sa.CheckConstraint(
            "max_pp >= 0", name="ck_tournament_stages_max_pp_not_negative"
        ),
        sa.CheckConstraint(
            "min_weight >= 0", name="ck_tournament_stages_min_weight_not_negative"
        ),
        sa.ForeignKeyConstraint(
            ["tournament_id"], ["tournaments.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "tournament_id",
            "starts_at",
            name="uq_tournament_stages_tournament_id_starts_at",
            deferrable=True,
            initially="IMMEDIATE",
        ),
    )
    op.create_index(
        op.f("ix_tournament_stages_tournament_id"),
        "tournament_stages",
        ["tournament_id"],
        unique=False,
    )
    op.create_table(
        "stage_sessions",
        sa.Column("stage_id", sa.Uuid(), nullable=False),
        sa.Column("session_order", sa.Integer(), nullable=False),
        sa.Column(
            "is_qualifier",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("track_layout_id", sa.Uuid(), nullable=False),
        sa.Column("required_car_id", sa.Uuid(), nullable=True),
        sa.Column("duration_kind", DURATION_KIND, nullable=False),
        sa.Column("duration_value", sa.Integer(), nullable=False),
        sa.Column("tyre_class", TYRE_CLASS, nullable=False),
        sa.Column(
            "allowed_tyre_compounds", postgresql.ARRAY(sa.Text()), nullable=False
        ),
        sa.Column(
            "required_tyre_compounds",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
        sa.Column(
            "min_pit_stops", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("fuel_consumption_rate", sa.Integer(), nullable=True),
        sa.Column("tyre_wear_rate", sa.Integer(), nullable=False),
        sa.Column("time_progression_rate", sa.Integer(), nullable=False),
        sa.Column("refuel_speed", sa.Integer(), nullable=True),
        sa.Column("start_type", START_TYPE, nullable=True),
        sa.Column("start_fuel", sa.Integer(), nullable=True),
        sa.Column("start_time", sa.Text(), nullable=False),
        sa.Column(
            "wall_collision_penalty", PENALTY_KIND, server_default="off", nullable=False
        ),
        sa.Column(
            "track_limits_penalty", PENALTY_KIND, server_default="weak", nullable=False
        ),
        sa.Column(
            "opponent_collision_penalty",
            PENALTY_KIND,
            server_default="off",
            nullable=False,
        ),
        sa.Column(
            "pitlane_penalty",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "flag_rules", sa.Boolean(), server_default=sa.text("true"), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.CheckConstraint(
            "NOT is_qualifier OR duration_kind = 'minute'",
            name="ck_stage_sessions_qualifier_is_timed",
        ),
        sa.CheckConstraint(
            "allowed_tyre_compounds <@ ARRAY['soft', 'medium', 'hard']::text[]",
            name="ck_stage_sessions_allowed_tyre_compounds_valid",
        ),
        sa.CheckConstraint(
            "required_tyre_compounds <@ ARRAY['soft', 'medium', 'hard']::text[]",
            name="ck_stage_sessions_required_tyre_compounds_valid",
        ),
        sa.CheckConstraint(
            "start_time IN ('Early dawn', 'Dawn', 'Sunrise', 'Early morning', 'Late morning', 'Afternoon', 'Evening', 'Sunset', 'Twilight', 'Night', 'Midnight')",
            name="ck_stage_sessions_start_time_valid",
        ),
        sa.CheckConstraint(
            "(fuel_consumption_rate IS NULL) = (refuel_speed IS NULL)",
            name="ck_stage_sessions_refuel_speed_iff_fuel_consumption",
        ),
        sa.CheckConstraint(
            "cardinality(allowed_tyre_compounds) >= 1",
            name="ck_stage_sessions_allowed_tyre_compounds_not_empty",
        ),
        sa.CheckConstraint(
            "duration_value > 0", name="ck_stage_sessions_duration_value_positive"
        ),
        sa.CheckConstraint(
            "fuel_consumption_rate IS NULL OR fuel_consumption_rate > 0",
            name="ck_stage_sessions_fuel_consumption_rate_positive",
        ),
        sa.CheckConstraint(
            "min_pit_stops >= 0", name="ck_stage_sessions_min_pit_stops_not_negative"
        ),
        sa.CheckConstraint(
            "refuel_speed IS NULL OR refuel_speed > 0",
            name="ck_stage_sessions_refuel_speed_positive",
        ),
        sa.CheckConstraint(
            "required_tyre_compounds <@ allowed_tyre_compounds",
            name="ck_stage_sessions_required_within_allowed_tyre_compounds",
        ),
        sa.CheckConstraint(
            "session_order >= 1", name="ck_stage_sessions_session_order_positive"
        ),
        sa.CheckConstraint(
            "start_fuel IS NULL OR start_fuel > 0",
            name="ck_stage_sessions_start_fuel_positive",
        ),
        sa.CheckConstraint(
            "time_progression_rate > 0",
            name="ck_stage_sessions_time_progression_rate_positive",
        ),
        sa.CheckConstraint(
            "tyre_wear_rate > 0", name="ck_stage_sessions_tyre_wear_rate_positive"
        ),
        sa.ForeignKeyConstraint(["required_car_id"], ["cars.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["stage_id"], ["tournament_stages.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["track_layout_id"], ["track_layouts.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "stage_id",
            "session_order",
            name="uq_stage_sessions_stage_id_session_order",
            deferrable=True,
            initially="IMMEDIATE",
        ),
    )
    op.create_index(
        op.f("ix_stage_sessions_required_car_id"),
        "stage_sessions",
        ["required_car_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_stage_sessions_stage_id"), "stage_sessions", ["stage_id"], unique=False
    )
    op.create_index(
        op.f("ix_stage_sessions_track_layout_id"),
        "stage_sessions",
        ["track_layout_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        op.f("ix_stage_sessions_track_layout_id"), table_name="stage_sessions"
    )
    op.drop_index(op.f("ix_stage_sessions_stage_id"), table_name="stage_sessions")
    op.drop_index(
        op.f("ix_stage_sessions_required_car_id"), table_name="stage_sessions"
    )
    op.drop_table("stage_sessions")
    op.drop_index(
        op.f("ix_tournament_stages_tournament_id"), table_name="tournament_stages"
    )
    op.drop_table("tournament_stages")
    op.drop_index(op.f("ix_tournaments_status"), table_name="tournaments")
    op.drop_index(op.f("ix_tournaments_organizer_id"), table_name="tournaments")
    op.drop_table("tournaments")

    bind = op.get_bind()
    for enum in reversed(NEW_ENUMS):
        enum.drop(bind, checkfirst=True)
