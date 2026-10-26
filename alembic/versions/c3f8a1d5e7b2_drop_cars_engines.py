"""drop cars engines

Revision ID: c3f8a1d5e7b2
Revises: b7e2d9f4a6c1
Create Date: 2026-10-26 17:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c3f8a1d5e7b2"
down_revision: Union[str, Sequence[str], None] = "b7e2d9f4a6c1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SNAPSHOT_CHECK = "ck_car_sync_changes_snapshot_unless_archive"
SNAPSHOT_REQUIRED = (
    "manufacturer_external_id IS NOT NULL"
    " AND model IS NOT NULL"
    " AND pp IS NOT NULL"
    " AND is_vgt IS NOT NULL"
)


def upgrade() -> None:
    """Upgrade schema."""
    # Nothing reads or writes the number of engines any more.
    op.drop_constraint(SNAPSHOT_CHECK, "car_sync_changes", type_="check")
    op.drop_column("car_sync_changes", "engines")
    op.create_check_constraint(
        SNAPSHOT_CHECK,
        "car_sync_changes",
        f"kind = 'archive' OR ({SNAPSHOT_REQUIRED})",
    )
    op.drop_column("cars", "engines")


def downgrade() -> None:
    """Downgrade schema."""
    # The counts are gone: every car gets one engine back.
    op.add_column(
        "cars",
        sa.Column(
            "engines", sa.Integer(), server_default=sa.text("1"), nullable=False
        ),
    )
    op.drop_constraint(SNAPSHOT_CHECK, "car_sync_changes", type_="check")
    op.add_column("car_sync_changes", sa.Column("engines", sa.Integer()))
    op.execute(
        "UPDATE car_sync_changes SET engines = 1 WHERE kind <> 'archive'"
    )
    op.create_check_constraint(
        SNAPSHOT_CHECK,
        "car_sync_changes",
        f"kind = 'archive' OR ({SNAPSHOT_REQUIRED} AND engines IS NOT NULL)",
    )
