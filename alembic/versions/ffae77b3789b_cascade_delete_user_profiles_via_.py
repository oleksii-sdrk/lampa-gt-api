"""cascade-delete user_profiles via trigger instead of FK

Revision ID: ffae77b3789b
Revises: e937fc9bfa3c
Create Date: 2026-09-18 18:27:54.132616

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ffae77b3789b"
down_revision: Union[str, Sequence[str], None] = "e937fc9bfa3c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # auth.users lives in a schema this app doesn't manage, so we don't
    # keep a DB-level FK to it. Cleanup on user deletion is instead
    # handled by a security-definer trigger -- Supabase's own documented
    # alternative to an ON DELETE CASCADE FK for this exact situation.
    op.drop_constraint(
        "user_profiles_user_id_fkey", "user_profiles", type_="foreignkey"
    )

    op.execute(
        """
        create function public.delete_user_profile()
        returns trigger
        language plpgsql
        security definer set search_path = ''
        as $$
        begin
          delete from public.user_profiles where user_id = old.id;
          return old;
        end;
        $$
        """
    )

    op.execute(
        """
        create trigger on_auth_user_deleted
        after delete on auth.users
        for each row execute procedure public.delete_user_profile()
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("drop trigger if exists on_auth_user_deleted on auth.users")
    op.execute("drop function if exists public.delete_user_profile()")
    op.create_foreign_key(
        "user_profiles_user_id_fkey",
        "user_profiles",
        "users",
        ["user_id"],
        ["id"],
        referent_schema="auth",
        ondelete="CASCADE",
    )
