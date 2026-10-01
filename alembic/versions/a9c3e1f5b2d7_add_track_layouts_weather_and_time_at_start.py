"""add track_layouts weather flags, weather_slot_duration and time_at_start

Revision ID: a9c3e1f5b2d7
Revises: b4d2f7a1c9e3
Create Date: 2026-10-01 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a9c3e1f5b2d7"
down_revision: Union[str, Sequence[str], None] = "b4d2f7a1c9e3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TIME_AT_START_VALUES = (
    "Early dawn",
    "Dawn",
    "Sunrise",
    "Early morning",
    "Late morning",
    "Afternoon",
    "Evening",
    "Sunset",
    "Twilight",
    "Night",
    "Midnight",
)


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "track_layouts",
        sa.Column("has_rain", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.add_column(
        "track_layouts",
        sa.Column("has_night", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.add_column(
        "track_layouts",
        sa.Column(
            "weather_slot_duration",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.add_column(
        "track_layouts",
        sa.Column(
            "time_at_start",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.create_check_constraint(
        "ck_track_layouts_time_at_start_valid",
        "track_layouts",
        "time_at_start <@ ARRAY["
        + ", ".join(f"'{value}'" for value in TIME_AT_START_VALUES)
        + "]::text[]",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "ck_track_layouts_time_at_start_valid", "track_layouts", type_="check"
    )
    op.drop_column("track_layouts", "time_at_start")
    op.drop_column("track_layouts", "weather_slot_duration")
    op.drop_column("track_layouts", "has_night")
    op.drop_column("track_layouts", "has_rain")
