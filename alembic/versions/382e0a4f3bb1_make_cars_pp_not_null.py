"""make cars.pp not null

Revision ID: 382e0a4f3bb1
Revises: c9e2a4b6d8f0
Create Date: 2026-10-16 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "382e0a4f3bb1"
down_revision: Union[str, Sequence[str], None] = "c9e2a4b6d8f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # No car has a null pp, so this fails loudly if one does.
    op.alter_column("cars", "pp", existing_type=sa.Double(), nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column("cars", "pp", existing_type=sa.Double(), nullable=True)
