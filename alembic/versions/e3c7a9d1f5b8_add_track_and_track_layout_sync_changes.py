"""add track_sync_changes and track_layout_sync_changes

Revision ID: e3c7a9d1f5b8
Revises: d8b5f2c9e1a7
Create Date: 2026-10-28 17:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e3c7a9d1f5b8"
down_revision: Union[str, Sequence[str], None] = "d8b5f2c9e1a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TRACK_LAYOUT_SYNC_CHANGE_KINDS = ("create", "update", "archive", "restore")


def _existing_enum(name: str) -> postgresql.ENUM:
    return postgresql.ENUM(name=name, create_type=False)


def _id_and_created_at() -> list[sa.Column]:
    return [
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
    ]


def upgrade() -> None:
    """Upgrade schema."""
    postgresql.ENUM(
        *TRACK_LAYOUT_SYNC_CHANGE_KINDS, name="track_layout_sync_change_kind"
    ).create(op.get_bind())

    op.create_table(
        "track_sync_changes",
        *_id_and_created_at(),
        sa.Column("external_id", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("country", _existing_enum("track_country")),
        sa.Column("logo_url", sa.Text()),
    )

    op.create_table(
        "track_layout_sync_changes",
        *_id_and_created_at(),
        sa.Column(
            "kind",
            _existing_enum("track_layout_sync_change_kind"),
            nullable=False,
        ),
        sa.Column(
            "track_layout_id",
            sa.Uuid(),
            sa.ForeignKey("track_layouts.id", ondelete="CASCADE"),
            unique=True,
        ),
        sa.Column("external_id", sa.Text(), nullable=False, unique=True),
        sa.Column("track_external_id", sa.Text()),
        sa.Column("name", sa.Text()),
        sa.Column("length_m", sa.Integer()),
        sa.Column("straight_m", sa.Double()),
        sa.Column("elevation_gap_m", sa.Double()),
        sa.Column("corner_count", sa.Integer()),
        sa.CheckConstraint(
            "(kind = 'create') = (track_layout_id IS NULL)",
            name="ck_track_layout_sync_changes_track_layout_id_matches_kind",
        ),
        sa.CheckConstraint(
            "kind = 'archive' OR ("
            "track_external_id IS NOT NULL"
            " AND name IS NOT NULL"
            " AND length_m IS NOT NULL"
            " AND straight_m IS NOT NULL"
            " AND elevation_gap_m IS NOT NULL"
            " AND corner_count IS NOT NULL)",
            name="ck_track_layout_sync_changes_snapshot_unless_archive",
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("track_layout_sync_changes")
    op.drop_table("track_sync_changes")
    postgresql.ENUM(name="track_layout_sync_change_kind").drop(op.get_bind())
