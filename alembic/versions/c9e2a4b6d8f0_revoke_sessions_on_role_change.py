"""revoke auth sessions when a user's role changes

Revision ID: c9e2a4b6d8f0
Revises: b8d1f3a5c7e9
Create Date: 2026-10-14 12:05:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c9e2a4b6d8f0"
down_revision: Union[str, Sequence[str], None] = "b8d1f3a5c7e9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # The role is baked into the JWT (see custom_access_token_hook), so a
    # role change is not visible until the token is reissued. Deleting the
    # user's sessions (their refresh tokens cascade) makes the next token
    # refresh fail, which signs the user out and forces a fresh sign-in with
    # the new role. Fires on role changes only: other profile edits must not
    # log anyone out.
    op.execute(
        """
        create function public.revoke_sessions_on_role_change()
        returns trigger
        language plpgsql
        security definer set search_path = ''
        as $$
        begin
          delete from auth.sessions where user_id = new.user_id;
          return new;
        end;
        $$
        """
    )

    op.execute(
        """
        create trigger on_user_profile_role_changed
        after update of role on public.user_profiles
        for each row
        when (old.role is distinct from new.role)
        execute procedure public.revoke_sessions_on_role_change()
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(
        "drop trigger if exists on_user_profile_role_changed "
        "on public.user_profiles"
    )
    op.execute("drop function if exists public.revoke_sessions_on_role_change()")
