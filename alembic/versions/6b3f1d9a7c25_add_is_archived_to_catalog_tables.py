"""add is_archived to cars, manufacturers, tracks and track_layouts

Revision ID: 6b3f1d9a7c25
Revises: 551dac134778
Create Date: 2026-10-06 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6b3f1d9a7c25"
down_revision: Union[str, Sequence[str], None] = "551dac134778"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = ("cars", "manufacturers", "tracks", "track_layouts")


def upgrade() -> None:
    """Upgrade schema."""
    for table in TABLES:
        op.add_column(
            table,
            sa.Column(
                "is_archived",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            ),
        )


def downgrade() -> None:
    """Downgrade schema."""
    for table in reversed(TABLES):
        op.drop_column(table, "is_archived")
