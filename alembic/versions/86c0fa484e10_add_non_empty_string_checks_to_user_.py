"""make psn_id nullable and add non-blank checks to user profiles

Revision ID: 86c0fa484e10
Revises: 76048252b25d
Create Date: 2026-10-08 10:01:26.010772

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "86c0fa484e10"
down_revision: Union[str, Sequence[str], None] = "76048252b25d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# A profile is created empty (see the auth.users trigger), so every text
# column is either NULL or a non-blank string. Alembic autogenerate doesn't
# detect CHECK constraints, hence they are listed by hand.
_NOT_BLANK_COLUMNS = (
    "psn_id",
    "display_name",
    "telegram_slug",
    "full_name",
    "location",
    "avatar_url",
    "youtube_url",
)


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "user_profiles", "psn_id", existing_type=sa.VARCHAR(), nullable=True
    )

    for column in _NOT_BLANK_COLUMNS:
        # Blank values would make the constraint below fail to apply.
        op.execute(
            f"update user_profiles set {column} = null "
            f"where char_length(btrim({column})) = 0"
        )
        op.create_check_constraint(
            f"ck_user_profiles_{column}_not_blank",
            "user_profiles",
            f"char_length(btrim({column})) > 0",
        )


def downgrade() -> None:
    """Downgrade schema."""
    for column in _NOT_BLANK_COLUMNS:
        op.drop_constraint(
            f"ck_user_profiles_{column}_not_blank",
            "user_profiles",
            type_="check",
        )

    # Fails if any profile still has no psn_id (e.g. rows created by the
    # auth.users trigger); those have to be resolved by hand first.
    op.alter_column(
        "user_profiles", "psn_id", existing_type=sa.VARCHAR(), nullable=False
    )
