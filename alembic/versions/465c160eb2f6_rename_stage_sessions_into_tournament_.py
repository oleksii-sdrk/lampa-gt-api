"""rename stage_sessions into tournament_stage_sessions

Revision ID: 465c160eb2f6
Revises: 44e630ea418d
Create Date: 2026-10-07 12:04:30.684746

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "465c160eb2f6"
down_revision: Union[str, Sequence[str], None] = "44e630ea418d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

OLD = "stage_sessions"
NEW = "tournament_stage_sessions"

FOREIGN_KEY_COLUMNS = ("required_car_id", "stage_id", "track_layout_id")
# Check name suffixes, old -> new. The longest one is shortened, because with
# the longer table name it would exceed Postgres' 63-byte identifier limit and
# be silently truncated.
CHECKS = {
    "session_order_positive": "session_order_positive",
    "duration_value_positive": "duration_value_positive",
    "qualifier_is_timed": "qualifier_is_timed",
    "allowed_tyre_compounds_not_empty": "allowed_tyre_compounds_not_empty",
    "allowed_tyre_compounds_valid": "allowed_tyre_compounds_valid",
    "required_tyre_compounds_valid": "required_tyre_compounds_valid",
    "required_within_allowed_tyre_compounds": "required_within_allowed_compounds",
    "min_pit_stops_not_negative": "min_pit_stops_not_negative",
    "fuel_consumption_rate_positive": "fuel_consumption_rate_positive",
    "tyre_wear_rate_positive": "tyre_wear_rate_positive",
    "time_progression_rate_positive": "time_progression_rate_positive",
    "refuel_speed_positive": "refuel_speed_positive",
    "refuel_speed_iff_fuel_consumption": "refuel_speed_iff_fuel_consumption",
    "start_fuel_positive": "start_fuel_positive",
    "start_time_valid": "start_time_valid",
}


def _renames(*, reverse: bool) -> None:
    """Rename the table and every object whose name is derived from it.

    A plain rename keeps the data and the enum types, and renaming a constraint
    renames its backing index as well.
    """
    old, new = (NEW, OLD) if reverse else (OLD, NEW)

    constraints = {
        f"{OLD}_pkey": f"{NEW}_pkey",
        f"uq_{OLD}_stage_id_session_order": f"uq_{NEW}_stage_id_session_order",
    }
    for column in FOREIGN_KEY_COLUMNS:
        constraints[f"{OLD}_{column}_fkey"] = f"{NEW}_{column}_fkey"
    for before, after in CHECKS.items():
        constraints[f"ck_{OLD}_{before}"] = f"ck_{NEW}_{after}"
    indexes = {
        f"ix_{OLD}_{column}": f"ix_{NEW}_{column}" for column in FOREIGN_KEY_COLUMNS
    }

    op.rename_table(old, new)
    for before, after in constraints.items():
        if reverse:
            before, after = after, before
        op.execute(f"ALTER TABLE {new} RENAME CONSTRAINT {before} TO {after}")
    for before, after in indexes.items():
        if reverse:
            before, after = after, before
        op.execute(f"ALTER INDEX {before} RENAME TO {after}")


def upgrade() -> None:
    """Upgrade schema."""
    _renames(reverse=False)


def downgrade() -> None:
    """Downgrade schema."""
    _renames(reverse=True)
