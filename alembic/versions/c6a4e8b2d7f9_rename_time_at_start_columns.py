"""rename the time at start columns

Revision ID: c6a4e8b2d7f9
Revises: b3e7f1a9c5d2
Create Date: 2026-10-28 13:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c6a4e8b2d7f9"
down_revision: Union[str, Sequence[str], None] = "b3e7f1a9c5d2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# A layout offers the times a race can start at; a session picks one.
RENAMES = (
    ("track_layouts", "time_at_start", "time_at_start_presets"),
    ("tournament_stage_sessions", "start_time", "time_at_start"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for table, old, new in RENAMES:
        op.alter_column(table, old, new_column_name=new)


def downgrade() -> None:
    """Downgrade schema."""
    for table, old, new in reversed(RENAMES):
        op.alter_column(table, new, new_column_name=old)
