"""make cars.category not null

Revision ID: 551dac134778
Revises: f8a2c4e6b1d3
Create Date: 2026-10-06 12:00:00.000000

"""

from typing import Sequence, Union

from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "551dac134778"
down_revision: Union[str, Sequence[str], None] = "f8a2c4e6b1d3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CATEGORY = postgresql.ENUM(
    "road", "group", "vgt", name="car_category", create_type=False
)


def upgrade() -> None:
    """Upgrade schema."""
    # The column was added nullable because existing rows had no source for
    # it. Every row has a value now, so this fails loudly if one does not.
    op.alter_column("cars", "category", existing_type=CATEGORY, nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("cars", "category", existing_type=CATEGORY, nullable=True)
