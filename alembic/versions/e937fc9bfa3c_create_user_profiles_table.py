"""create user_profiles table

Revision ID: e937fc9bfa3c
Revises:
Create Date: 2026-09-18 16:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e937fc9bfa3c"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Drop the old, empty Drizzle-managed table (and its RLS policy via
    # CASCADE) — Alembic (backend) becomes the owner of user_profiles
    # from here on; the frontend's Drizzle migrations for this table are
    # retired.
    op.execute("DROP TABLE IF EXISTS public.user_profiles CASCADE")

    user_role = postgresql.ENUM("USER", "ADMIN", name="user_role")
    user_role.create(op.get_bind(), checkfirst=True)

    # create_type=False: the type was just created explicitly above.
    # Without this, create_table's own before_create hook tries to
    # CREATE TYPE user_role a second time and fails with
    # DuplicateObjectError.
    role_column_type = postgresql.ENUM(
        "USER", "ADMIN", name="user_role", create_type=False
    )

    op.create_table(
        "user_profiles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("psn_id", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=True),
        sa.Column("full_name", sa.String(), nullable=True),
        sa.Column("location", sa.String(), nullable=True),
        sa.Column("avatar_url", sa.String(), nullable=True),
        sa.Column("telegram_slug", sa.String(), nullable=True),
        sa.Column("youtube_url", sa.String(), nullable=True),
        sa.Column("role", role_column_type, nullable=False, server_default="USER"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        # auth.users is Supabase-managed (same Postgres database, different
        # schema) — not part of this app's own migrations. Alembic emits
        # this as a plain DDL string reference, so no local metadata
        # object for auth.users is needed.
        sa.ForeignKeyConstraint(["user_id"], ["auth.users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_index(
        op.f("ix_user_profiles_psn_id"), "user_profiles", ["psn_id"], unique=True
    )
    op.create_unique_constraint(None, "user_profiles", ["display_name"])
    op.create_unique_constraint(None, "user_profiles", ["telegram_slug"])
    op.create_unique_constraint(None, "user_profiles", ["youtube_url"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("user_profiles")
    postgresql.ENUM(name="user_role").drop(op.get_bind(), checkfirst=True)
