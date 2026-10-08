"""convert varchar columns to text

Revision ID: c4e6a8b0d2f1
Revises: a3c5e7f9b1d2
Create Date: 2026-10-08 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c4e6a8b0d2f1"
down_revision: Union[str, Sequence[str], None] = "a3c5e7f9b1d2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# In Postgres varchar without a length and text are stored identically, so
# this is a binary-coercible change (no table rewrite). It only makes the
# schema consistent with the models, which declare every string column as
# sa.Text explicitly.
_COLUMNS = (
    ("cars", "bhp_power"),
    ("cars", "details_url"),
    ("cars", "max_torque"),
    ("cars", "model"),
    ("cars", "tagline"),
    ("cars", "thumbnail_url"),
    ("manufacturers", "brand"),
    ("manufacturers", "logo_url"),
    ("tournament_stages", "title"),
    ("tournaments", "community_name"),
    ("tournaments", "community_url"),
    ("tournaments", "cover_image_url"),
    ("tournaments", "title"),
    ("track_layouts", "name"),
    ("tracks", "country"),
    ("tracks", "name"),
    ("tracks", "thumbnail_url"),
    ("user_profiles", "avatar_url"),
    ("user_profiles", "display_name"),
    ("user_profiles", "full_name"),
    ("user_profiles", "location"),
    ("user_profiles", "psn_id"),
    ("user_profiles", "telegram_slug"),
    ("user_profiles", "youtube_url"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for table, column in _COLUMNS:
        op.alter_column(
            table, column, type_=sa.Text(), existing_type=sa.String()
        )


def downgrade() -> None:
    """Downgrade schema."""
    for table, column in _COLUMNS:
        op.alter_column(
            table, column, type_=sa.String(), existing_type=sa.Text()
        )
