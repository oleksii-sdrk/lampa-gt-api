"""drop is_archived from manufacturers and tracks

Revision ID: 6810bb8ae6c1
Revises: c4e6a8b0d2f1
Create Date: 2026-10-14 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "6810bb8ae6c1"
down_revision: Union[str, Sequence[str], None] = "c4e6a8b0d2f1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# A manufacturer or a track has no archived flag of its own: the API derives
# it from its cars or layouts. (parent table, child table, child FK column)
PARENTS = (
    ("manufacturers", "cars", "manufacturer_id"),
    ("tracks", "track_layouts", "track_id"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for parent, _, _ in PARENTS:
        op.drop_column(parent, "is_archived")


def downgrade() -> None:
    """Downgrade schema."""
    for parent, child, fk in PARENTS:
        op.add_column(
            parent,
            sa.Column(
                "is_archived",
                sa.Boolean(),
                server_default=sa.false(),
                nullable=False,
            ),
        )
        # Archived when it has children and none of them is active.
        op.execute(
            f"""
            UPDATE {parent} p SET is_archived = true
            WHERE EXISTS (SELECT 1 FROM {child} c WHERE c.{fk} = p.id)
              AND NOT EXISTS (
                  SELECT 1 FROM {child} c
                  WHERE c.{fk} = p.id AND NOT c.is_archived
              )
            """
        )
