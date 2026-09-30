"""cars: integer spec columns, double precision pp, non-empty description

Revision ID: 7c1e5a9d2b34
Revises: f6046004d0d5
Create Date: 2026-09-30 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7c1e5a9d2b34"
down_revision: Union[str, Sequence[str], None] = "f6046004d0d5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# cc / kg / mm as published by GT7 are always whole numbers.
_INTEGER_COLUMNS = ("displacement", "weight", "length", "width", "height")


def upgrade() -> None:
    """Upgrade schema."""
    # Go through numeric first: real -> numeric keeps 6 significant digits
    # (440.85), whereas real -> double precision directly would widen the
    # float32 bits (440.8500061035156).
    op.alter_column(
        "cars",
        "pp",
        existing_type=sa.REAL(),
        type_=sa.Double(),
        existing_nullable=True,
        postgresql_using="round(pp::numeric, 2)::double precision",
    )

    for column in _INTEGER_COLUMNS:
        op.alter_column(
            "cars",
            column,
            existing_type=sa.REAL(),
            type_=sa.Integer(),
            existing_nullable=True,
            postgresql_using=f"round({column})::integer",
        )

    op.create_check_constraint(
        "ck_cars_description_not_empty", "cars", "char_length(description) > 0"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_cars_description_not_empty", "cars", type_="check")

    for column in _INTEGER_COLUMNS:
        op.alter_column(
            "cars",
            column,
            existing_type=sa.Integer(),
            type_=sa.REAL(),
            existing_nullable=True,
            postgresql_using=f"{column}::real",
        )

    op.alter_column(
        "cars",
        "pp",
        existing_type=sa.Double(),
        type_=sa.REAL(),
        existing_nullable=True,
        postgresql_using="pp::real",
    )
