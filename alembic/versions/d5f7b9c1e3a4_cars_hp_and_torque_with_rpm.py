"""cars: add hp_power_rpm, store max_torque in N·m with max_torque_rpm, drop bhp_power

Revision ID: d5f7b9c1e3a4
Revises: 9b2d4f6a8c1e
Create Date: 2026-10-20 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d5f7b9c1e3a4"
down_revision: Union[str, Sequence[str], None] = "9b2d4f6a8c1e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

HP_RPM_CHECK = "ck_cars_hp_power_rpm_needs_value"
TORQUE_RPM_CHECK = "ck_cars_max_torque_rpm_needs_value"


def upgrade() -> None:
    """Upgrade schema."""
    # The values are not converted here: hp_power, hp_power_rpm, max_torque and
    # max_torque_rpm are filled from the official car list by a one-off script.
    # The old hp_power was derived from BHP with the wrong factor.
    op.drop_column("cars", "bhp_power")
    op.drop_column("cars", "max_torque")
    op.add_column("cars", sa.Column("max_torque", sa.Double()))
    op.add_column("cars", sa.Column("hp_power_rpm", sa.Integer()))
    op.add_column("cars", sa.Column("max_torque_rpm", sa.Integer()))

    op.create_check_constraint(
        HP_RPM_CHECK, "cars", "hp_power_rpm IS NULL OR hp_power IS NOT NULL"
    )
    op.create_check_constraint(
        TORQUE_RPM_CHECK,
        "cars",
        "max_torque_rpm IS NULL OR max_torque IS NOT NULL",
    )


def downgrade() -> None:
    """Downgrade schema."""
    # The dropped BHP and kgfm strings are not recoverable: they come back
    # empty.
    op.drop_constraint(HP_RPM_CHECK, "cars", type_="check")
    op.drop_constraint(TORQUE_RPM_CHECK, "cars", type_="check")

    op.drop_column("cars", "hp_power_rpm")
    op.drop_column("cars", "max_torque_rpm")
    op.drop_column("cars", "max_torque")
    op.add_column("cars", sa.Column("max_torque", sa.Text()))
    op.add_column("cars", sa.Column("bhp_power", sa.Text()))
