"""user avatars in storage

Revision ID: a7d2c5e9f3b1
Revises: f4c8e2a6b1d9
Create Date: 2026-10-28 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a7d2c5e9f3b1"
down_revision: Union[str, Sequence[str], None] = "f4c8e2a6b1d9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # The avatar is in the `avatars` bucket under the user's id; nothing set
    # the old column, it had no form.
    op.drop_constraint(
        "ck_user_profiles_avatar_url_not_blank", "user_profiles"
    )
    op.drop_column("user_profiles", "avatar_url")
    op.add_column(
        "user_profiles",
        sa.Column(
            "has_avatar",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("user_profiles", "has_avatar")
    op.add_column("user_profiles", sa.Column("avatar_url", sa.Text()))
    op.create_check_constraint(
        "ck_user_profiles_avatar_url_not_blank",
        "user_profiles",
        "char_length(btrim(avatar_url)) > 0",
    )
