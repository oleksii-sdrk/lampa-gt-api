"""drop_external_id_columns_catalog_tables

Revision ID: 76048252b25d
Revises: ecf041106901
Create Date: 2026-10-08 09:05:19.798219

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '76048252b25d'
down_revision: Union[str, Sequence[str], None] = 'ecf041106901'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Dropping the column also drops the ck_*_external_id_not_blank check.
    op.drop_constraint(op.f('manufacturers_external_id_key'), 'manufacturers', type_='unique')
    op.drop_column('manufacturers', 'external_id')
    op.drop_constraint(op.f('track_layouts_external_id_key'), 'track_layouts', type_='unique')
    op.drop_column('track_layouts', 'external_id')
    op.drop_constraint(op.f('tracks_external_id_key'), 'tracks', type_='unique')
    op.drop_column('tracks', 'external_id')


def downgrade() -> None:
    """Downgrade schema.

    The original external ids are gone, so rows get placeholders (uuid text
    for tracks / layouts, a running number for manufacturers).
    """
    op.add_column('tracks', sa.Column('external_id', sa.VARCHAR(), nullable=True))
    op.execute("UPDATE tracks SET external_id = id::text")
    op.alter_column('tracks', 'external_id', nullable=False)
    op.create_unique_constraint(op.f('tracks_external_id_key'), 'tracks', ['external_id'])
    op.create_check_constraint(
        'ck_tracks_external_id_not_blank', 'tracks', 'char_length(btrim(external_id)) > 0'
    )

    op.add_column('track_layouts', sa.Column('external_id', sa.VARCHAR(), nullable=True))
    op.execute("UPDATE track_layouts SET external_id = id::text")
    op.alter_column('track_layouts', 'external_id', nullable=False)
    op.create_unique_constraint(op.f('track_layouts_external_id_key'), 'track_layouts', ['external_id'])
    op.create_check_constraint(
        'ck_track_layouts_external_id_not_blank', 'track_layouts', 'char_length(btrim(external_id)) > 0'
    )

    op.add_column('manufacturers', sa.Column('external_id', sa.INTEGER(), nullable=True))
    op.execute(
        "UPDATE manufacturers SET external_id = m.rn "
        "FROM (SELECT id, row_number() OVER (ORDER BY id) AS rn FROM manufacturers) m "
        "WHERE manufacturers.id = m.id"
    )
    op.alter_column('manufacturers', 'external_id', nullable=False)
    op.create_unique_constraint(op.f('manufacturers_external_id_key'), 'manufacturers', ['external_id'])
