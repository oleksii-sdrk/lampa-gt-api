"""rename cars id to external_id with uuid pk and manufacturer fk

Revision ID: 30d95b3e6ef3
Revises: 3bbee5deefa0
Create Date: 2026-09-25 16:39:52.613353

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "30d95b3e6ef3"
down_revision: Union[str, Sequence[str], None] = "3bbee5deefa0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # id (int) -> external_id, new id (uuid) as PK. Mirrors what
    # 3bbee5deefa0 did for manufacturers -- external_id stays forever as
    # the stable join-key back to the original scrape source.
    op.execute("ALTER TABLE cars RENAME COLUMN id TO external_id")

    op.add_column(
        "cars",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
    )

    # car_listings.car_id (still int at this point) FKs straight into
    # cars_pkey -- Postgres refuses to drop a PK/unique index that a FK still
    # depends on, so it has to be dropped and re-pointed at external_id
    # (still int, same values) before cars_pkey can move to the new uuid id.
    op.drop_constraint(
        "car_listings_car_id_cars_id_fk", "car_listings", type_="foreignkey"
    )

    op.drop_constraint("cars_pkey", "cars", type_="primary")
    op.create_primary_key("cars_pkey", "cars", ["id"])
    op.create_unique_constraint("cars_external_id_key", "cars", ["external_id"])

    op.create_foreign_key(
        "car_listings_car_id_cars_id_fk",
        "car_listings",
        "cars",
        ["car_id"],
        ["external_id"],
        ondelete="CASCADE",
    )

    # new FK column, backfilled from the still-live brand_id before it's
    # dropped -- joins on the two tables' original scraped int ids
    # (cars.brand_id / manufacturers.external_id), which are both still
    # alive at this point in the migration.
    op.add_column(
        "cars",
        sa.Column("manufacturer_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.execute(
        """
        UPDATE cars
        SET manufacturer_id = manufacturers.id
        FROM manufacturers
        WHERE manufacturers.external_id = cars.brand_id
        """
    )
    op.alter_column("cars", "manufacturer_id", nullable=False)

    # name matches what 3bbee5deefa0.upgrade() actually created (it renamed
    # brands -> manufacturers first and re-pointed this FK at
    # manufacturers.external_id under a new name) -- not the pre-3bbee5deefa0
    # name.
    op.drop_constraint(
        "cars_brand_id_manufacturers_external_id_fk", "cars", type_="foreignkey"
    )
    op.drop_column("cars", "brand_id")

    op.create_foreign_key(
        "cars_manufacturer_id_manufacturers_id_fk",
        "cars",
        "manufacturers",
        ["manufacturer_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    # indexes the model declares (index=True) that don't exist yet --
    # live DB only ever had cars_pkey before this migration.
    op.create_index(op.f("ix_cars_country"), "cars", ["country"])
    op.create_index(op.f("ix_cars_group"), "cars", ["group"])
    op.create_index(op.f("ix_cars_drivetrain"), "cars", ["drivetrain"])
    op.create_index(op.f("ix_cars_aspiration"), "cars", ["aspiration"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_cars_aspiration"), table_name="cars")
    op.drop_index(op.f("ix_cars_drivetrain"), table_name="cars")
    op.drop_index(op.f("ix_cars_group"), table_name="cars")
    op.drop_index(op.f("ix_cars_country"), table_name="cars")

    op.drop_constraint(
        "cars_manufacturer_id_manufacturers_id_fk", "cars", type_="foreignkey"
    )

    op.add_column(
        "cars",
        sa.Column("brand_id", sa.Integer(), nullable=True),
    )
    op.execute(
        """
        UPDATE cars
        SET brand_id = manufacturers.external_id
        FROM manufacturers
        WHERE manufacturers.id = cars.manufacturer_id
        """
    )
    op.alter_column("cars", "brand_id", nullable=False)
    # name/target must exactly match what 3bbee5deefa0.upgrade() created --
    # its own downgrade() expects to find this constraint under this name.
    op.create_foreign_key(
        "cars_brand_id_manufacturers_external_id_fk",
        "cars",
        "manufacturers",
        ["brand_id"],
        ["external_id"],
        ondelete="RESTRICT",
    )

    op.drop_column("cars", "manufacturer_id")

    # same dependency problem as in upgrade(), mirrored: whatever revision
    # comes after this one leaves car_listings_car_id_cars_id_fk pointing at
    # cars.id (uuid) by the time its own downgrade hands control back here --
    # it has to come off before cars_pkey (on that uuid id) can be dropped.
    op.drop_constraint(
        "car_listings_car_id_cars_id_fk", "car_listings", type_="foreignkey"
    )

    op.drop_constraint("cars_external_id_key", "cars", type_="unique")
    op.drop_constraint("cars_pkey", "cars", type_="primary")
    op.drop_column("cars", "id")
    op.create_primary_key("cars_pkey", "cars", ["external_id"])

    op.execute("ALTER TABLE cars RENAME COLUMN external_id TO id")

    op.create_foreign_key(
        "car_listings_car_id_cars_id_fk",
        "car_listings",
        "cars",
        ["car_id"],
        ["id"],
        ondelete="CASCADE",
    )
