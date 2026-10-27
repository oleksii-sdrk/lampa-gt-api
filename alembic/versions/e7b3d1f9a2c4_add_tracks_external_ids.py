"""add tracks and track layouts external ids, drop weather slot duration

Revision ID: e7b3d1f9a2c4
Revises: d4a9c2e6f1b8
Create Date: 2026-10-27 18:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e7b3d1f9a2c4"
down_revision: Union[str, Sequence[str], None] = "d4a9c2e6f1b8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# GT7's id of every stored layout, by its track's GT7 id and its own name:
# the names are ours, the numbers alone leave six of them ambiguous.
LAYOUT_EXTERNAL_IDS = (
    ("000971", "24h Layout", "d60ebc"),
    ("000971", "Full Course", "3c4be1"),
    ("051834", "Full Course", "da093f"),
    ("083de2", "Gran Prix Layout", "aa8dc5"),
    ("083de2", "National Layout", "d84128"),
    ("083de2", "No Chicane", "a5d0f0"),
    ("083de2", "Rallycross Layout", "3bee8b"),
    ("08df62", "Gardens", "1a1157"),
    ("08df62", "Gardens Reverse", "a93c4d"),
    ("08df62", "Seaside", "36a3db"),
    ("08df62", "Seaside Reverse", "1095b7"),
    ("16ccbf", "Miyabi", "53f1ef"),
    ("16ccbf", "Yamagiwa", "6dfca5"),
    ("16ccbf", "Yamagiwa + Miyabi", "6d5688"),
    ("16ccbf", "Yamagiwa + Miyabi Reverse", "341218"),
    ("16ccbf", "Yamagiwa Reverse", "d83aeb"),
    ("184eaa", "Full Course", "1fb373"),
    ("184eaa", "Full Course Reverse", "092b5e"),
    ("1d5980", "Full Course", "c272b2"),
    ("1d5980", "No Chicane", "fbd5bc"),
    ("246f6d", "24h", "fd4818"),
    ("246f6d", "Endurance", "31acde"),
    ("246f6d", "Endurance II", "592211"),
    ("246f6d", "Gran Prix", "2066d9"),
    ("246f6d", "Nordschleife", "12ceac"),
    ("246f6d", "Nordschleife Tourist", "8dd16b"),
    ("246f6d", "Sprint", "9ec2c6"),
    ("27adb9", "Full Course", "d3bd76"),
    ("28b64f", "Full Course", "ec1eb6"),
    ("2b352d", "Long Track", "40e254"),
    ("2b352d", "Long Track Reverse", "154e68"),
    ("2b352d", "Short Track", "26e1df"),
    ("2b352d", "Short Track Reverse", "96dc0c"),
    ("2b352d", "Tri-Oval", "97aa3b"),
    ("2b352d", "Tri-Oval Reverse", "44b0a2"),
    ("39f155", "Centre", "46b3d9"),
    ("39f155", "Centre Reverse", "bccdd8"),
    ("39f155", "East", "7828c0"),
    ("39f155", "East End", "cdd5eb"),
    ("39f155", "East End Reverse", "a2910f"),
    ("39f155", "East Reverse", "d1f9b5"),
    ("39f155", "Full Course", "5ba087"),
    ("39f155", "Full Course Reverse", "71b4d8"),
    ("39f155", "West", "e829d7"),
    ("39f155", "West End", "ab5c32"),
    ("39f155", "West End Reverse", "5f2207"),
    ("39f155", "West Reverse", "297b7f"),
    ("4b2a08", "Full Course", "e86599"),
    ("512b99", "Full Course", "6e659a"),
    ("664e17", "Full Course", "d066e4"),
    ("664e17", "Short Course", "b1c9f8"),
    ("678583", "Full Course", "8d429d"),
    ("678583", "Full Course Reverse", "24f937"),
    ("71bfba", "Full Course", "89bb71"),
    ("71bfba", "Full Course Reverse", "98a1b3"),
    ("748156", "Layout A", "e9eec1"),
    ("748156", "Layout A Reverse", "630793"),
    ("748156", "Layout B", "394c28"),
    ("748156", "Layout B Reverse", "62b62e"),
    ("748156", "Layout C", "3a0fe1"),
    ("748156", "Layout C Reverse", "c4a6df"),
    ("8d9953", "Full Course", "1d0c5e"),
    ("8d9953", "Shortcut Course", "2c2c67"),
    ("971481", "Full Course", "6bf104"),
    ("971481", "Full Course Reverse", "edfde6"),
    ("971481", "Infield A", "890aef"),
    ("971481", "Infield A Reverse", "940193"),
    ("971481", "Infield B", "02e205"),
    ("971481", "Infield B Reverse", "c42430"),
    ("9a42fb", "Full Course", "65e108"),
    ("9a42fb", "Full Course Reverse", "ede05f"),
    ("a768c9", "Layout A", "954433"),
    ("a768c9", "Layout A Reverse", "9f7218"),
    ("a768c9", "Layout B", "c81c02"),
    ("a768c9", "Layout B Reverse", "893d93"),
    ("a768c9", "Layout C", "041ba3"),
    ("a768c9", "Layout C Reverse", "5c21c8"),
    ("bbe708", "Test Course", "42ea84"),
    ("bbe708", "Test Course Reverse", "131d9e"),
    ("bbe708", "Village", "81f860"),
    ("bbe708", "Village Reverse", "ef9ee9"),
    ("c5de8a", "Full Course", "f18da2"),
    ("c75e61", "Full Course", "6cdd45"),
    ("c81494", "Full Course", "0457d4"),
    ("c81494", "Full Course Reverse", "f3e708"),
    ("cea600", "Lake", "14872f"),
    ("cea600", "Lake Reverse", "46d3f1"),
    ("d1f17e", "Road Course", "c58e28"),
    ("d1f17e", "Tri-Oval", "d93f3a"),
    ("de15df", "Full Course", "ef3232"),
    ("df54ec", "Highway 1", "c2fd94"),
    ("df54ec", "Highway 1 Reverse", "19fb71"),
    ("df54ec", "South", "a8725d"),
    ("df54ec", "South Reverse", "b34920"),
    ("e60841", "Full Course", "802508"),
    ("e60841", "Full Course Reverse", "26514b"),
    ("e6ef89", "Long Course", "60d74b"),
    ("e6ef89", "Short Course", "59f32b"),
    ("e9dd33", "Central Clockwise", "5aeb53"),
    ("e9dd33", "Central Counterclockwise", "dcdc93"),
    ("e9dd33", "East Clockwise", "779efe"),
    ("e9dd33", "East Counterclockwise", "fd9a21"),
    ("e9dd33", "South Clockwise", "afcb24"),
    ("e9dd33", "South Counterclockwise", "80ef82"),
    ("ee72eb", "Full Course", "b72701"),
    ("f2875b", "Full Course", "795ed4"),
    ("f2875b", "Full Course Reverse", "45e222"),
    ("f3d2aa", "Grand Prix Circuit", "3f4c16"),
    ("f3d2aa", "Indy Circuit", "4ff578"),
    ("f8bd64", "Full Course", "e6817f"),
    ("f8bd64", "No Chicane", "f9e0f3"),
    ("f99788", "Full Course", "f3f7f9"),
    ("f99788", "Short Track", "c7e77c"),
    ("fb6d1f", "Big Willow", "381321"),
    ("fb6d1f", "Horse Thief Mile", "38d7ae"),
    ("fb6d1f", "Horse Thief Mile Reverse", "bcfdfc"),
    ("fb6d1f", "Streets of Willow Springs", "1d6a80"),
    ("fb6d1f", "Streets of Willow Springs Reverse", "9caea1"),
    ("fd167d", "East Course", "4414cb"),
    ("fd167d", "Full Course", "6e378b"),
    ("fe330b", "Full Course", "101516"),
)


def upgrade() -> None:
    """Upgrade schema."""
    # A track's GT7 id names its logo, ".../assets/<id>-<hash>.png".
    op.add_column("tracks", sa.Column("external_id", sa.Text()))
    op.execute(
        "UPDATE tracks SET external_id ="
        " substring(thumbnail_url from '/([0-9a-f]{6})-[^/]*$')"
    )
    op.alter_column("tracks", "external_id", nullable=False)
    op.create_unique_constraint(
        "tracks_external_id_key", "tracks", ["external_id"]
    )

    op.add_column("track_layouts", sa.Column("external_id", sa.Text()))
    values = ", ".join(
        f"('{track}', '{name}', '{layout}')"
        for track, name, layout in LAYOUT_EXTERNAL_IDS
    )
    op.execute(
        "UPDATE track_layouts AS l SET external_id = v.layout"
        f" FROM (VALUES {values}) AS v (track, name, layout), tracks AS t"
        " WHERE t.id = l.track_id AND t.external_id = v.track"
        " AND l.name = v.name"
    )
    # Fails on a layout the list does not know, rather than leave it out.
    op.alter_column("track_layouts", "external_id", nullable=False)
    op.create_unique_constraint(
        "track_layouts_external_id_key", "track_layouts", ["external_id"]
    )

    # Nothing reads it, and GT7 does not have it.
    op.drop_column("track_layouts", "weather_slot_duration")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column(
        "track_layouts",
        sa.Column(
            "weather_slot_duration",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.drop_constraint(
        "track_layouts_external_id_key", "track_layouts", type_="unique"
    )
    op.drop_column("track_layouts", "external_id")
    op.drop_constraint("tracks_external_id_key", "tracks", type_="unique")
    op.drop_column("tracks", "external_id")
