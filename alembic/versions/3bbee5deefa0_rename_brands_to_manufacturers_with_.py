"""rename brands to manufacturers with uuid pk

Revision ID: 3bbee5deefa0
Revises: ffae77b3789b
Create Date: 2026-09-24 14:19:41.922857

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3bbee5deefa0"
down_revision: Union[str, Sequence[str], None] = "ffae77b3789b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # brands -> manufacturers, id (int) -> external_id, new id (uuid) as PK.
    # cars.brand_id's FK is bound to the specific PK index being replaced,
    # so it has to be dropped and recreated against the new external_id
    # unique constraint -- cars.brand_id itself (an int column) is
    # untouched, this is pure constraint bookkeeping, not a cars migration.
    op.execute("ALTER TABLE brands RENAME TO manufacturers")
    op.execute("ALTER TABLE manufacturers RENAME COLUMN id TO external_id")

    op.add_column(
        "manufacturers",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
    )

    op.drop_constraint("cars_brand_id_brands_id_fk", "cars", type_="foreignkey")
    op.drop_constraint("brands_pkey", "manufacturers", type_="primary")

    op.create_primary_key("manufacturers_pkey", "manufacturers", ["id"])
    op.create_unique_constraint(
        "manufacturers_external_id_key", "manufacturers", ["external_id"]
    )
    op.create_unique_constraint("manufacturers_brand_key", "manufacturers", ["brand"])
    op.create_unique_constraint(
        "manufacturers_logo_url_key", "manufacturers", ["logo_url"]
    )

    op.create_foreign_key(
        "cars_brand_id_manufacturers_external_id_fk",
        "cars",
        "manufacturers",
        ["brand_id"],
        ["external_id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "cars_brand_id_manufacturers_external_id_fk", "cars", type_="foreignkey"
    )

    op.drop_constraint("manufacturers_logo_url_key", "manufacturers", type_="unique")
    op.drop_constraint("manufacturers_brand_key", "manufacturers", type_="unique")
    op.drop_constraint("manufacturers_external_id_key", "manufacturers", type_="unique")
    op.drop_constraint("manufacturers_pkey", "manufacturers", type_="primary")
    op.drop_column("manufacturers", "id")

    op.create_primary_key("brands_pkey", "manufacturers", ["external_id"])

    op.execute("ALTER TABLE manufacturers RENAME COLUMN external_id TO id")
    op.execute("ALTER TABLE manufacturers RENAME TO brands")

    op.create_foreign_key(
        "cars_brand_id_brands_id_fk",
        "cars",
        "brands",
        ["brand_id"],
        ["id"],
        ondelete="RESTRICT",
    )
