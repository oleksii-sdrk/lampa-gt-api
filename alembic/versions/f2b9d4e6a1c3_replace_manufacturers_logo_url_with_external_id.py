"""replace manufacturers logo_url with external_id

Revision ID: f2b9d4e6a1c3
Revises: e4a7c2f9b8d1
Create Date: 2026-10-23 13:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f2b9d4e6a1c3"
down_revision: Union[str, Sequence[str], None] = "e4a7c2f9b8d1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LOGO_URL_PREFIX = (
    "https://www.gran-turismo.com/common/dist/gt7/carlist/tuner_logos/light/tnr"
)
LOGO_URL_SUFFIX = ".png"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "manufacturers", sa.Column("external_id", sa.Integer(), nullable=True)
    )
    # Only a logo_url of the exact format yields an id. Any other leaves the
    # row NULL, and the NOT NULL below then fails the whole migration before
    # logo_url is dropped.
    pattern = (
        f"^{LOGO_URL_PREFIX}([0-9]+){LOGO_URL_SUFFIX}$".replace(".", r"\.")
    )
    op.execute(
        "UPDATE manufacturers"
        f" SET external_id = substring(logo_url FROM '{pattern}')::integer"
    )
    op.alter_column("manufacturers", "external_id", nullable=False)
    op.create_unique_constraint(
        "manufacturers_external_id_key", "manufacturers", ["external_id"]
    )

    # Dropping the column also drops manufacturers_logo_url_key.
    op.drop_column("manufacturers", "logo_url")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "manufacturers", sa.Column("logo_url", sa.Text(), nullable=True)
    )
    op.execute(
        "UPDATE manufacturers"
        f" SET logo_url = '{LOGO_URL_PREFIX}' || external_id || '{LOGO_URL_SUFFIX}'"
    )
    op.alter_column("manufacturers", "logo_url", nullable=False)
    op.create_unique_constraint(
        "manufacturers_logo_url_key", "manufacturers", ["logo_url"]
    )

    op.drop_constraint(
        "manufacturers_external_id_key", "manufacturers", type_="unique"
    )
    op.drop_column("manufacturers", "external_id")
