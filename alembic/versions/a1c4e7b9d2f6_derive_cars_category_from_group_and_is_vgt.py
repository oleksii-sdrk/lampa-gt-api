"""derive cars category from group and is_vgt

Revision ID: a1c4e7b9d2f6
Revises: f2b9d4e6a1c3
Create Date: 2026-10-26 14:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a1c4e7b9d2f6"
down_revision: Union[str, Sequence[str], None] = "f2b9d4e6a1c3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CATEGORY_VALUES = ("road", "group", "vgt")
CATEGORY_CHECK = "ck_cars_group_matches_category"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "cars",
        sa.Column(
            "is_vgt", sa.Boolean(), server_default=sa.false(), nullable=False
        ),
    )
    op.execute("UPDATE cars SET is_vgt = category = 'vgt'")

    # The category is now the car's group, or vgt: nothing left to check.
    op.drop_constraint(CATEGORY_CHECK, "cars", type_="check")
    op.drop_index(op.f("ix_cars_category"), table_name="cars")
    op.drop_column("cars", "category")
    postgresql.ENUM(name="car_category").drop(op.get_bind(), checkfirst=True)


def downgrade() -> None:
    """Downgrade schema."""
    category_enum = postgresql.ENUM(*CATEGORY_VALUES, name="car_category")
    category_enum.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "cars",
        sa.Column(
            "category",
            postgresql.ENUM(
                *CATEGORY_VALUES, name="car_category", create_type=False
            ),
            nullable=True,
        ),
    )
    op.execute(
        "UPDATE cars SET category = CASE"
        " WHEN is_vgt THEN 'vgt'"
        " WHEN \"group\" IS NULL THEN 'road'"
        " ELSE 'group' END::car_category"
    )
    op.alter_column("cars", "category", nullable=False)
    op.create_index(op.f("ix_cars_category"), "cars", ["category"])
    op.create_check_constraint(
        CATEGORY_CHECK,
        "cars",
        "category = 'vgt'"
        " OR (category = 'road' AND \"group\" IS NULL)"
        " OR (category = 'group' AND \"group\" IS NOT NULL)",
    )

    op.drop_column("cars", "is_vgt")
