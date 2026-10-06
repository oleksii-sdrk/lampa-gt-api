"""drop track_layouts.full_name

Revision ID: 44e630ea418d
Revises: 6b3f1d9a7c25
Create Date: 2026-10-06 18:30:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "44e630ea418d"
down_revision: Union[str, Sequence[str], None] = "6b3f1d9a7c25"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(
        "ck_track_layouts_full_name_not_blank", "track_layouts", type_="check"
    )
    op.drop_column("track_layouts", "full_name")


def downgrade() -> None:
    """Downgrade schema."""
    # The dropped values are gone: restore the column from `name`.
    op.add_column("track_layouts", sa.Column("full_name", sa.String(), nullable=True))
    op.execute("UPDATE track_layouts SET full_name = name")
    op.alter_column("track_layouts", "full_name", nullable=False)
    op.create_check_constraint(
        "ck_track_layouts_full_name_not_blank",
        "track_layouts",
        "char_length(btrim(full_name)) > 0",
    )
