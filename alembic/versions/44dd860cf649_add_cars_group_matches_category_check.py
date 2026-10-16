"""add cars group-matches-category check

Revision ID: 44dd860cf649
Revises: 5e3eb1a125ff
Create Date: 2026-10-16 15:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "44dd860cf649"
down_revision: Union[str, Sequence[str], None] = "5e3eb1a125ff"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CHECK_NAME = "ck_cars_group_matches_category"


def upgrade() -> None:
    """Upgrade schema."""
    # Fails loudly if a road car has a group or a group car has none.
    op.create_check_constraint(
        CHECK_NAME,
        "cars",
        "category = 'vgt'"
        " OR (category = 'road' AND \"group\" IS NULL)"
        " OR (category = 'group' AND \"group\" IS NOT NULL)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(CHECK_NAME, "cars", type_="check")
