"""convert car_listings car_id to uuid fk

Revision ID: f6046004d0d5
Revises: 30d95b3e6ef3
Create Date: 2026-09-25 17:23:03.656900

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f6046004d0d5"
down_revision: Union[str, Sequence[str], None] = "30d95b3e6ef3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # car_listings.car_id (int, FK -> cars.id) has to follow cars.id's int
    # -> uuid switch from 30d95b3e6ef3. Backfill joins on cars.external_id,
    # which still holds the original scraped int id that car_listings.car_id
    # (old, pre-migration) values match.
    op.add_column(
        "car_listings",
        sa.Column("car_id_new", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.execute(
        """
        UPDATE car_listings
        SET car_id_new = cars.id
        FROM cars
        WHERE cars.external_id = car_listings.car_id
        """
    )
    op.alter_column("car_listings", "car_id_new", nullable=False)

    op.drop_constraint(
        "car_listings_car_id_cars_id_fk", "car_listings", type_="foreignkey"
    )
    op.drop_constraint("car_listings_pkey", "car_listings", type_="primary")
    op.drop_column("car_listings", "car_id")
    op.alter_column("car_listings", "car_id_new", new_column_name="car_id")

    op.create_primary_key("car_listings_pkey", "car_listings", ["car_id"])
    op.create_foreign_key(
        "car_listings_car_id_cars_id_fk",
        "car_listings",
        "cars",
        ["car_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "car_listings_car_id_cars_id_fk", "car_listings", type_="foreignkey"
    )
    op.drop_constraint("car_listings_pkey", "car_listings", type_="primary")

    op.add_column("car_listings", sa.Column("car_id_old", sa.Integer(), nullable=True))
    op.execute(
        """
        UPDATE car_listings
        SET car_id_old = cars.external_id
        FROM cars
        WHERE cars.id = car_listings.car_id
        """
    )
    op.alter_column("car_listings", "car_id_old", nullable=False)

    op.drop_column("car_listings", "car_id")
    op.alter_column("car_listings", "car_id_old", new_column_name="car_id")

    op.create_primary_key("car_listings_pkey", "car_listings", ["car_id"])
    # cars.id is still uuid at this point in the downgrade chain --
    # 30d95b3e6ef3.downgrade() (which turns it back into int) runs *after*
    # this one, so the restored int car_id has to FK into external_id, not
    # id. 30d95b3e6ef3.downgrade() re-points this same constraint at the
    # restored int id once it gets there.
    op.create_foreign_key(
        "car_listings_car_id_cars_id_fk",
        "car_listings",
        "cars",
        ["car_id"],
        ["external_id"],
        ondelete="CASCADE",
    )
