"""add manufacturer_sync_changes and car_sync_changes

Revision ID: b7e2d9f4a6c1
Revises: a1c4e7b9d2f6
Create Date: 2026-10-26 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b7e2d9f4a6c1"
down_revision: Union[str, Sequence[str], None] = "a1c4e7b9d2f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

MANUFACTURER_SYNC_CHANGE_KINDS = ("create", "update")
CAR_SYNC_CHANGE_KINDS = ("create", "update", "archive", "restore")


def _existing_enum(name: str) -> postgresql.ENUM:
    return postgresql.ENUM(name=name, create_type=False)


def upgrade() -> None:
    """Upgrade schema."""
    bind = op.get_bind()
    postgresql.ENUM(
        *MANUFACTURER_SYNC_CHANGE_KINDS, name="manufacturer_sync_change_kind"
    ).create(bind)
    postgresql.ENUM(*CAR_SYNC_CHANGE_KINDS, name="car_sync_change_kind").create(bind)

    op.create_table(
        "manufacturer_sync_changes",
        sa.Column(
            "id",
            sa.Uuid(),
            server_default=sa.text("gen_random_uuid()"),
            primary_key=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "kind",
            _existing_enum("manufacturer_sync_change_kind"),
            nullable=False,
        ),
        sa.Column(
            "manufacturer_id",
            sa.Uuid(),
            sa.ForeignKey("manufacturers.id", ondelete="CASCADE"),
            unique=True,
        ),
        sa.Column("external_id", sa.Integer(), nullable=False, unique=True),
        sa.Column("brand", sa.Text(), nullable=False),
        sa.Column("country", _existing_enum("manufacturer_country")),
        sa.CheckConstraint(
            "(kind = 'create') = (manufacturer_id IS NULL)",
            name="ck_manufacturer_sync_changes_manufacturer_id_matches_kind",
        ),
    )

    op.create_table(
        "car_sync_changes",
        sa.Column(
            "id",
            sa.Uuid(),
            server_default=sa.text("gen_random_uuid()"),
            primary_key=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("kind", _existing_enum("car_sync_change_kind"), nullable=False),
        sa.Column(
            "car_id",
            sa.Uuid(),
            sa.ForeignKey("cars.id", ondelete="CASCADE"),
            unique=True,
        ),
        sa.Column("external_id", sa.Integer(), nullable=False, unique=True),
        sa.Column("manufacturer_external_id", sa.Integer()),
        sa.Column("model", sa.Text()),
        sa.Column("pp", sa.Double()),
        sa.Column("group", _existing_enum("car_group")),
        sa.Column("is_vgt", sa.Boolean()),
        sa.Column("drivetrain", _existing_enum("drivetrain")),
        sa.Column("aspiration", _existing_enum("aspiration")),
        sa.Column("displacement", sa.Integer()),
        sa.Column("engines", sa.Integer()),
        sa.Column("hp_power", sa.Integer()),
        sa.Column("hp_power_rpm", sa.Integer()),
        sa.Column("max_torque", sa.Double()),
        sa.Column("max_torque_rpm", sa.Integer()),
        sa.Column("weight", sa.Integer()),
        sa.Column("length", sa.Integer()),
        sa.Column("width", sa.Integer()),
        sa.Column("height", sa.Integer()),
        sa.CheckConstraint(
            "(kind = 'create') = (car_id IS NULL)",
            name="ck_car_sync_changes_car_id_matches_kind",
        ),
        sa.CheckConstraint(
            "kind = 'archive' OR ("
            "manufacturer_external_id IS NOT NULL"
            " AND model IS NOT NULL"
            " AND pp IS NOT NULL"
            " AND is_vgt IS NOT NULL"
            " AND engines IS NOT NULL)",
            name="ck_car_sync_changes_snapshot_unless_archive",
        ),
        sa.CheckConstraint(
            "hp_power_rpm IS NULL OR hp_power IS NOT NULL",
            name="ck_car_sync_changes_hp_power_rpm_needs_value",
        ),
        sa.CheckConstraint(
            "max_torque_rpm IS NULL OR max_torque IS NOT NULL",
            name="ck_car_sync_changes_max_torque_rpm_needs_value",
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("car_sync_changes")
    op.drop_table("manufacturer_sync_changes")

    bind = op.get_bind()
    postgresql.ENUM(name="car_sync_change_kind").drop(bind)
    postgresql.ENUM(name="manufacturer_sync_change_kind").drop(bind)
