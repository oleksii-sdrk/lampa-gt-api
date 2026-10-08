"""create user_profiles row via trigger on auth.users insert

Revision ID: a3c5e7f9b1d2
Revises: 86c0fa484e10
Create Date: 2026-10-08 11:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a3c5e7f9b1d2"
down_revision: Union[str, Sequence[str], None] = "86c0fa484e10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Every auth user gets an empty profile row right away (only user_id is
    # set; role/timestamps come from column defaults). Needs psn_id to be
    # nullable. Kept trivial on purpose: an exception here would block
    # sign-ups. `on conflict do nothing` keeps it idempotent.
    op.execute(
        """
        create function public.create_user_profile()
        returns trigger
        language plpgsql
        security definer set search_path = ''
        as $$
        begin
          insert into public.user_profiles (user_id)
          values (new.id)
          on conflict (user_id) do nothing;
          return new;
        end;
        $$
        """
    )

    op.execute(
        """
        create trigger on_auth_user_created
        after insert on auth.users
        for each row execute procedure public.create_user_profile()
        """
    )

    # Users who signed up before the trigger existed.
    op.execute(
        """
        insert into public.user_profiles (user_id)
        select id from auth.users
        on conflict (user_id) do nothing
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Backfilled/empty profiles are left in place: they are valid rows.
    op.execute("drop trigger if exists on_auth_user_created on auth.users")
    op.execute("drop function if exists public.create_user_profile()")
