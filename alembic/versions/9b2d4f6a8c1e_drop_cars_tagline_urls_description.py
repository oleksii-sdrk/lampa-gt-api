"""drop cars tagline, thumbnail_url, details_url and description

Revision ID: 9b2d4f6a8c1e
Revises: 44dd860cf649
Create Date: 2026-10-20 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9b2d4f6a8c1e"
down_revision: Union[str, Sequence[str], None] = "44dd860cf649"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DESCRIPTION_CHECK = "ck_cars_description_not_empty"


def upgrade() -> None:
    """Upgrade schema."""
    # The URLs are now derived from external_id; tagline and description are
    # gone for good. `engines` stays: it is a column without a DTO field.
    op.drop_constraint(DESCRIPTION_CHECK, "cars", type_="check")
    op.drop_column("cars", "tagline")
    op.drop_column("cars", "thumbnail_url")
    op.drop_column("cars", "details_url")
    op.drop_column("cars", "description")


def downgrade() -> None:
    """Downgrade schema."""
    # Dropped text is not recoverable: tagline comes back empty, description
    # falls back to the model name, URLs are rebuilt from external_id.
    op.add_column(
        "cars",
        sa.Column("tagline", sa.Text(), server_default="", nullable=False),
    )
    op.add_column("cars", sa.Column("thumbnail_url", sa.Text(), nullable=True))
    op.add_column("cars", sa.Column("details_url", sa.Text(), nullable=True))
    op.add_column("cars", sa.Column("description", sa.Text(), nullable=True))

    op.execute(
        "UPDATE cars SET"
        " thumbnail_url = 'https://www.gran-turismo.com/common/dist/gt7/"
        "carlist/car_thumbnails/car' || external_id || '.png',"
        " details_url = 'https://www.gran-turismo.com/gb/gt7/carlist/id/car'"
        " || external_id,"
        " description = model"
    )

    op.alter_column("cars", "thumbnail_url", nullable=False)
    op.alter_column("cars", "details_url", nullable=False)
    op.alter_column("cars", "description", nullable=False)
    op.alter_column("cars", "tagline", server_default=None)

    op.create_check_constraint(
        DESCRIPTION_CHECK, "cars", "char_length(description) > 0"
    )
