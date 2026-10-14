"""add custom access token hook exposing user_role in the JWT

Revision ID: b8d1f3a5c7e9
Revises: 6810bb8ae6c1
Create Date: 2026-10-14 12:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b8d1f3a5c7e9"
down_revision: Union[str, Sequence[str], None] = "6810bb8ae6c1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Copies user_profiles.role into the access token as `user_role` so the
    # frontend proxy can gate routes from the JWT without a DB round trip.
    # The claim is not named `role`: that one is the Postgres role
    # ("authenticated") and must stay untouched. The hook still has to be
    # enabled in the Supabase dashboard (Authentication > Hooks > Custom
    # Access Token); it cannot be switched on from a migration.
    op.execute(
        """
        create function public.custom_access_token_hook(event jsonb)
        returns jsonb
        language plpgsql
        stable
        as $$
        declare
          profile_role text;
        begin
          select role::text into profile_role
          from public.user_profiles
          where user_id = (event->>'user_id')::uuid;

          return jsonb_set(
            event,
            '{claims,user_role}',
            to_jsonb(coalesce(profile_role, 'USER'))
          );
        end;
        $$
        """
    )

    op.execute("grant usage on schema public to supabase_auth_admin")
    op.execute(
        "grant execute on function public.custom_access_token_hook(jsonb) "
        "to supabase_auth_admin"
    )
    op.execute(
        "revoke execute on function public.custom_access_token_hook(jsonb) "
        "from authenticated, anon, public"
    )
    op.execute(
        "grant select on table public.user_profiles to supabase_auth_admin"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(
        "revoke select on table public.user_profiles from supabase_auth_admin"
    )
    op.execute(
        "drop function if exists public.custom_access_token_hook(jsonb)"
    )
