"""create tracks and track_layouts tables

Revision ID: b4d2f7a1c9e3
Revises: 7c1e5a9d2b34
Create Date: 2026-09-30 15:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b4d2f7a1c9e3"
down_revision: Union[str, Sequence[str], None] = "7c1e5a9d2b34"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "tracks",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("external_id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("country", sa.String(), nullable=False),
        sa.Column("thumbnail_url", sa.String(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="tracks_pkey"),
        sa.UniqueConstraint("external_id", name="tracks_external_id_key"),
        sa.CheckConstraint(
            "char_length(btrim(external_id)) > 0",
            name="ck_tracks_external_id_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(name)) > 0", name="ck_tracks_name_not_blank"
        ),
        sa.CheckConstraint(
            "char_length(btrim(country)) > 0", name="ck_tracks_country_not_blank"
        ),
        sa.CheckConstraint(
            "char_length(btrim(thumbnail_url)) > 0",
            name="ck_tracks_thumbnail_url_not_blank",
        ),
    )
    op.create_index(op.f("ix_tracks_country"), "tracks", ["country"])

    op.create_table(
        "track_layouts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("track_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("external_id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("length_m", sa.Integer(), nullable=False),
        sa.Column("straight_m", sa.Double(), nullable=False),
        sa.Column("elevation_gap_m", sa.Double(), nullable=False),
        sa.Column("corner_count", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="track_layouts_pkey"),
        sa.ForeignKeyConstraint(
            ["track_id"],
            ["tracks.id"],
            name="track_layouts_track_id_tracks_id_fk",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("external_id", name="track_layouts_external_id_key"),
        sa.CheckConstraint(
            "char_length(btrim(external_id)) > 0",
            name="ck_track_layouts_external_id_not_blank",
        ),
        sa.CheckConstraint(
            "char_length(btrim(name)) > 0", name="ck_track_layouts_name_not_blank"
        ),
        sa.CheckConstraint(
            "char_length(btrim(full_name)) > 0",
            name="ck_track_layouts_full_name_not_blank",
        ),
        sa.CheckConstraint("length_m > 0", name="ck_track_layouts_length_m_positive"),
        sa.CheckConstraint(
            "straight_m > 0", name="ck_track_layouts_straight_m_positive"
        ),
        sa.CheckConstraint(
            "elevation_gap_m >= 0",
            name="ck_track_layouts_elevation_gap_m_not_negative",
        ),
        sa.CheckConstraint(
            "corner_count > 0", name="ck_track_layouts_corner_count_positive"
        ),
    )
    op.create_index(op.f("ix_track_layouts_track_id"), "track_layouts", ["track_id"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_track_layouts_track_id"), table_name="track_layouts")
    op.drop_table("track_layouts")
    op.drop_index(op.f("ix_tracks_country"), table_name="tracks")
    op.drop_table("tracks")
