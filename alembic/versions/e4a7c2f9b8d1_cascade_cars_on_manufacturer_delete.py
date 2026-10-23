"""cascade cars on manufacturer delete

Revision ID: e4a7c2f9b8d1
Revises: d5f7b9c1e3a4
Create Date: 2026-10-23 12:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4a7c2f9b8d1"
down_revision: Union[str, Sequence[str], None] = "d5f7b9c1e3a4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

FK = "cars_manufacturer_id_manufacturers_id_fk"


def _recreate_fk(ondelete: str) -> None:
    op.drop_constraint(FK, "cars", type_="foreignkey")
    op.create_foreign_key(
        FK,
        "cars",
        "manufacturers",
        ["manufacturer_id"],
        ["id"],
        ondelete=ondelete,
    )


def upgrade() -> None:
    """Upgrade schema."""
    # Deleting a manufacturer deletes its cars. A car used in a tournament
    # still blocks it: tournament_stage_sessions.required_car_id is RESTRICT.
    _recreate_fk("CASCADE")


def downgrade() -> None:
    """Downgrade schema."""
    _recreate_fk("RESTRICT")
