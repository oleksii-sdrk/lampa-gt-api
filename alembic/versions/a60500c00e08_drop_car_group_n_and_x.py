"""drop N and X from car_group enum

Revision ID: a60500c00e08
Revises: 382e0a4f3bb1
Create Date: 2026-10-16 13:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a60500c00e08"
down_revision: Union[str, Sequence[str], None] = "382e0a4f3bb1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

OLD_GROUPS = ("1", "2", "3", "4", "B", "C", "N", "X")
NEW_GROUPS = ("1", "2", "3", "4", "B", "C")

ALLOWED_GROUPS_CHECK = "ck_tournament_stages_allowed_groups_valid"


def _enum_values(values: tuple[str, ...]) -> str:
    return ", ".join(f"'{v}'" for v in values)


def _text_array(values: tuple[str, ...]) -> str:
    return f"ARRAY[{_enum_values(values)}]::text[]"


def _swap_car_group(new_values: tuple[str, ...], null_values: tuple[str, ...]) -> None:
    """Replace the car_group type with one holding `new_values`.

    Postgres cannot drop enum values, so the old type is renamed, a new one
    is created under the same name, cars.group is cast over (values in
    `null_values` become NULL) and the old type is dropped. The cast rebuilds
    ix_cars_group.
    """
    op.execute("ALTER TYPE car_group RENAME TO car_group_old")
    op.execute(f"CREATE TYPE car_group AS ENUM ({_enum_values(new_values)})")
    null_list = _enum_values(null_values)
    op.execute(
        f"""
        ALTER TABLE cars ALTER COLUMN "group" TYPE car_group
        USING (
            CASE WHEN "group"::text IN ({null_list}) THEN NULL
            ELSE "group"::text END
        )::car_group
        """
    )
    op.execute("DROP TYPE car_group_old")


def _recreate_allowed_groups_check(values: tuple[str, ...]) -> None:
    op.drop_constraint(ALLOWED_GROUPS_CHECK, "tournament_stages", type_="check")
    op.create_check_constraint(
        ALLOWED_GROUPS_CHECK,
        "tournament_stages",
        f"allowed_groups <@ {_text_array(values)}",
    )


def upgrade() -> None:
    """Upgrade schema."""
    # Cars in groups N and X lose their group (NULL). No tournament stage
    # allows N or X, so the new CHECK holds for all existing rows.
    _swap_car_group(NEW_GROUPS, null_values=("N", "X"))
    _recreate_allowed_groups_check(NEW_GROUPS)


def downgrade() -> None:
    """Downgrade schema.

    Restores the type and the CHECK only; cars that were set to NULL for N/X
    are not restored.
    """
    _recreate_allowed_groups_check(OLD_GROUPS)
    _swap_car_group(OLD_GROUPS, null_values=())
