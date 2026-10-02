"""move country to manufacturers as pg enum, add region, drop cars.country

Revision ID: c5e8a2d4f6b1
Revises: a9c3e1f5b2d7
Create Date: 2026-10-02 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import context, op

# revision identifiers, used by Alembic.
revision: str = "c5e8a2d4f6b1"
down_revision: Union[str, Sequence[str], None] = "a9c3e1f5b2d7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

COUNTRY_VALUES = ("at", "cn", "cz", "de", "fr", "gb", "it", "jp", "kr", "se", "us")
REGION_VALUES = ("Europe", "Asia", "America")

_COUNTRIES_SQL = ", ".join(f"'{v}'" for v in COUNTRY_VALUES)

_REGION_CASE_SQL = """
CASE country::text
    WHEN 'at' THEN 'Europe'
    WHEN 'cz' THEN 'Europe'
    WHEN 'de' THEN 'Europe'
    WHEN 'fr' THEN 'Europe'
    WHEN 'gb' THEN 'Europe'
    WHEN 'it' THEN 'Europe'
    WHEN 'se' THEN 'Europe'
    WHEN 'cn' THEN 'Asia'
    WHEN 'jp' THEN 'Asia'
    WHEN 'kr' THEN 'Asia'
    WHEN 'us' THEN 'America'
END
"""


def _fail_on_unmigratable_data() -> None:
    if context.is_offline_mode():
        # --sql only renders statements, there is no data to inspect.
        return

    bind = op.get_bind()

    no_cars = (
        bind.execute(
            sa.text(
                "SELECT m.brand FROM manufacturers m "
                "LEFT JOIN cars c ON c.manufacturer_id = m.id "
                "WHERE c.id IS NULL ORDER BY m.brand"
            )
        )
        .scalars()
        .all()
    )
    ambiguous = (
        bind.execute(
            sa.text(
                "SELECT m.brand FROM manufacturers m "
                "JOIN cars c ON c.manufacturer_id = m.id "
                "GROUP BY m.id, m.brand HAVING count(DISTINCT c.country) > 1 "
                "ORDER BY m.brand"
            )
        )
        .scalars()
        .all()
    )
    unknown = (
        bind.execute(
            sa.text(
                "SELECT DISTINCT country FROM cars "
                f"WHERE country NOT IN ({_COUNTRIES_SQL}) ORDER BY country"
            )
        )
        .scalars()
        .all()
    )

    if no_cars or ambiguous or unknown:
        raise RuntimeError(
            "Cannot derive manufacturers.country from cars.country: "
            f"manufacturers without cars={no_cars}, "
            f"manufacturers with several countries={ambiguous}, "
            f"unsupported cars.country values={unknown}"
        )


def upgrade() -> None:
    """Upgrade schema."""
    _fail_on_unmigratable_data()

    bind = op.get_bind()
    country_enum = postgresql.ENUM(*COUNTRY_VALUES, name="manufacturer_country")
    region_enum = postgresql.ENUM(*REGION_VALUES, name="manufacturer_region")
    country_enum.create(bind, checkfirst=True)
    region_enum.create(bind, checkfirst=True)

    # create_type=False: the types were just created explicitly above.
    op.add_column(
        "manufacturers",
        sa.Column(
            "country",
            postgresql.ENUM(
                *COUNTRY_VALUES, name="manufacturer_country", create_type=False
            ),
            nullable=True,
        ),
    )
    op.add_column(
        "manufacturers",
        sa.Column(
            "region",
            postgresql.ENUM(
                *REGION_VALUES, name="manufacturer_region", create_type=False
            ),
            nullable=True,
        ),
    )

    # All cars of a manufacturer share one country (checked above), so any
    # of them will do.
    op.execute(
        "UPDATE manufacturers m SET country = ("
        "SELECT c.country FROM cars c WHERE c.manufacturer_id = m.id LIMIT 1"
        ")::manufacturer_country"
    )
    op.execute(
        f"UPDATE manufacturers SET region = ({_REGION_CASE_SQL})::manufacturer_region"
    )

    op.alter_column("manufacturers", "country", nullable=False)
    op.alter_column("manufacturers", "region", nullable=False)
    op.create_index(op.f("ix_manufacturers_country"), "manufacturers", ["country"])
    op.create_index(op.f("ix_manufacturers_region"), "manufacturers", ["region"])

    op.drop_index(op.f("ix_cars_country"), table_name="cars")
    op.drop_column("cars", "country")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "cars",
        sa.Column("country", sa.String(), server_default="unknown", nullable=False),
    )
    op.execute(
        "UPDATE cars c SET country = m.country::text "
        "FROM manufacturers m WHERE m.id = c.manufacturer_id"
    )
    op.create_index(op.f("ix_cars_country"), "cars", ["country"])

    op.drop_index(op.f("ix_manufacturers_region"), table_name="manufacturers")
    op.drop_index(op.f("ix_manufacturers_country"), table_name="manufacturers")
    op.drop_column("manufacturers", "region")
    op.drop_column("manufacturers", "country")

    bind = op.get_bind()
    postgresql.ENUM(name="manufacturer_region").drop(bind, checkfirst=True)
    postgresql.ENUM(name="manufacturer_country").drop(bind, checkfirst=True)
