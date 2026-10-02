"""add cars.category as pg enum

Revision ID: d7a3f9b1c4e6
Revises: c5e8a2d4f6b1
Create Date: 2026-10-02 14:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d7a3f9b1c4e6"
down_revision: Union[str, Sequence[str], None] = "c5e8a2d4f6b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CATEGORY_VALUES = ("road", "group", "vgt")


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    category_enum = postgresql.ENUM(*CATEGORY_VALUES, name="car_category")
    category_enum.create(bind, checkfirst=True)

    # Nullable: existing rows have no source to derive the category from.
    # create_type=False: the type was just created explicitly above.
    op.add_column(
        "cars",
        sa.Column(
            "category",
            postgresql.ENUM(*CATEGORY_VALUES, name="car_category", create_type=False),
            nullable=True,
        ),
    )
    op.create_index(op.f("ix_cars_category"), "cars", ["category"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_cars_category"), table_name="cars")
    op.drop_column("cars", "category")

    bind = op.get_bind()
    postgresql.ENUM(name="car_category").drop(bind, checkfirst=True)
