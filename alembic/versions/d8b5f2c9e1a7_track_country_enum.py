"""track country as an enum

Revision ID: d8b5f2c9e1a7
Revises: c6a4e8b2d7f9
Create Date: 2026-10-28 15:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d8b5f2c9e1a7"
down_revision: Union[str, Sequence[str], None] = "c6a4e8b2d7f9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# The codes the stored tracks already have.
TRACK_COUNTRY_VALUES = (
    "ae",
    "at",
    "au",
    "be",
    "br",
    "ca",
    "ch",
    "de",
    "es",
    "fr",
    "gb",
    "hr",
    "it",
    "jp",
    "us",
)


def upgrade() -> None:
    """Upgrade schema."""
    values = ", ".join(f"'{v}'" for v in TRACK_COUNTRY_VALUES)
    op.execute(f"CREATE TYPE track_country AS ENUM ({values})")

    # The enum keeps a blank one out on its own.
    op.drop_constraint("ck_tracks_country_not_blank", "tracks")
    op.execute(
        "ALTER TABLE tracks ALTER COLUMN country"
        " TYPE track_country USING country::track_country"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE tracks ALTER COLUMN country TYPE text")
    op.create_check_constraint(
        "ck_tracks_country_not_blank",
        "tracks",
        "char_length(btrim(country)) > 0",
    )
    op.execute("DROP TYPE track_country")
