"""shorten aspiration values

Revision ID: d4a9c2e6f1b8
Revises: c3f8a1d5e7b2
Create Date: 2026-10-27 12:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d4a9c2e6f1b8"
down_revision: Union[str, Sequence[str], None] = "c3f8a1d5e7b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# The values keep only the abbreviation; spelling it out is for the UI.
# Renaming a label changes every row that holds it, in cars and in
# car_sync_changes alike.
RENAMES = (
    ("EV (Electric Vehicle)", "EV"),
    ("NA (Naturally Aspirated)", "NA"),
    ("SC (Supercharger)", "SC"),
    ("TC (Turbocharger)", "TC"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for old, new in RENAMES:
        op.execute(f"ALTER TYPE aspiration RENAME VALUE '{old}' TO '{new}'")


def downgrade() -> None:
    """Downgrade schema."""
    for old, new in RENAMES:
        op.execute(f"ALTER TYPE aspiration RENAME VALUE '{new}' TO '{old}'")
