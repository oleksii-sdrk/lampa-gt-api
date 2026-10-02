"""cars: rename max_power to bhp_power, add hp_power backfilled from it

Revision ID: e1b6c8d3a2f5
Revises: d7a3f9b1c4e6
Create Date: 2026-10-02 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e1b6c8d3a2f5"
down_revision: Union[str, Sequence[str], None] = "d7a3f9b1c4e6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Rename instead of drop + add so the "599 BHP / 6,800 rpm" strings survive.
    op.alter_column("cars", "max_power", new_column_name="bhp_power")
    op.add_column("cars", sa.Column("hp_power", sa.Integer(), nullable=True))

    # HP = BHP * 0.98632. The number is the part before "BHP" and may carry
    # thousands separators ("1,000 BHP / 7,000 rpm"). round() on numeric rounds
    # half away from zero; on double precision it would be half-to-even.
    # Rows that don't match the pattern keep hp_power NULL.
    op.execute(
        r"""
        UPDATE cars
        SET hp_power = round(
            replace(
                substring(bhp_power from '(?i)^\s*([0-9][0-9,]*(?:\.[0-9]+)?)\s*BHP'),
                ',', ''
            )::numeric * 0.98632
        )::integer
        WHERE bhp_power ~* '^\s*[0-9][0-9,]*(\.[0-9]+)?\s*BHP'
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("cars", "hp_power")
    op.alter_column("cars", "bhp_power", new_column_name="max_power")
