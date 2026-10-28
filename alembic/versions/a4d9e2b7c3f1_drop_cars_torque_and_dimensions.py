"""drop cars torque and dimensions

Revision ID: a4d9e2b7c3f1
Revises: e3c7a9d1f5b8
Create Date: 2026-10-28 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a4d9e2b7c3f1"
down_revision: Union[str, Sequence[str], None] = "e3c7a9d1f5b8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES = ("cars", "car_sync_changes")
DIMENSIONS = ("length", "width", "height")


def upgrade() -> None:
    """Upgrade schema."""
    # Nothing reads or writes the torque and the dimensions any more.
    for table in TABLES:
        op.drop_constraint(
            f"ck_{table}_max_torque_rpm_needs_value", table, type_="check"
        )
        op.drop_column(table, "max_torque")
        op.drop_column(table, "max_torque_rpm")

        for column in DIMENSIONS:
            op.drop_column(table, column)


def downgrade() -> None:
    """Downgrade schema."""
    # The values are gone: the columns come back empty, and the next catalog
    # sync stages GT7's ones as updates.
    for table in TABLES:
        op.add_column(table, sa.Column("max_torque", sa.Double()))
        op.add_column(table, sa.Column("max_torque_rpm", sa.Integer()))

        for column in DIMENSIONS:
            op.add_column(table, sa.Column(column, sa.Integer()))

        op.create_check_constraint(
            f"ck_{table}_max_torque_rpm_needs_value",
            table,
            "max_torque_rpm IS NULL OR max_torque IS NOT NULL",
        )
