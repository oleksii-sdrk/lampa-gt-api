"""catalog images in storage, layouts bop and pit stop time

Revision ID: f4c8e2a6b1d9
Revises: e7b3d1f9a2c4
Create Date: 2026-10-27 21:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f4c8e2a6b1d9"
down_revision: Union[str, Sequence[str], None] = "e7b3d1f9a2c4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

BOP_VALUES = ("low", "mid", "high")

# The BoP and the pit stop time of every stored layout, by its GT7 id, as
# gt7.com.ua lists them (Nürburgring Endurance II, which it does not list,
# takes Endurance's). None where it has none.
LAYOUT_DETAILS = (
    ("02e205", "high", 19),
    ("041ba3", "high", 14),
    ("0457d4", "mid", 15),
    ("092b5e", "high", 29),
    ("101516", "mid", 30),
    ("1095b7", "mid", 14),
    ("12ceac", "high", 22),
    ("131d9e", "mid", 10),
    ("14872f", "low", 13),
    ("154e68", "high", 12),
    ("19fb71", "mid", 10),
    ("1a1157", "mid", 14),
    ("1d0c5e", "mid", 13),
    ("1d6a80", "low", 15),
    ("1fb373", "high", 29),
    ("2066d9", "mid", 23),
    ("24f937", "low", None),
    ("26514b", "mid", 26),
    ("26e1df", "high", 9),
    ("297b7f", "mid", 17),
    ("2c2c67", "mid", 13),
    ("31acde", "high", 22),
    ("341218", "mid", 14),
    ("36a3db", "mid", 14),
    ("381321", "mid", 11),
    ("38d7ae", "low", 14),
    ("394c28", "low", 17),
    ("3a0fe1", "low", 17),
    ("3bee8b", "low", 28),
    ("3c4be1", "high", 25),
    ("3f4c16", "low", 9),
    ("40e254", "high", 12),
    ("42ea84", "mid", 10),
    ("4414cb", "mid", 22),
    ("44b0a2", "high", 9),
    ("45e222", "mid", 10),
    ("46b3d9", "low", 17),
    ("46d3f1", "low", 13),
    ("4ff578", "low", 11),
    ("53f1ef", "mid", 14),
    ("592211", "high", 22),
    ("59f32b", "mid", 10),
    ("5aeb53", "mid", 19),
    ("5ba087", "mid", 17),
    ("5c21c8", "high", 14),
    ("5f2207", "mid", 17),
    ("60d74b", "mid", 10),
    ("62b62e", "low", 17),
    ("630793", "high", 17),
    ("65e108", "high", 10),
    ("6bf104", "high", 19),
    ("6cdd45", "low", 32),
    ("6d5688", "mid", 14),
    ("6dfca5", "mid", 14),
    ("6e378b", "mid", 21),
    ("6e659a", "high", 20),
    ("71b4d8", "mid", 17),
    ("779efe", "high", 10),
    ("7828c0", "low", 17),
    ("795ed4", "mid", 10),
    ("802508", "mid", 26),
    ("80ef82", "high", 10),
    ("81f860", "low", 10),
    ("890aef", "mid", 19),
    ("893d93", "mid", 14),
    ("89bb71", "high", 6),
    ("8d429d", "low", None),
    ("8dd16b", "high", 22),
    ("940193", "mid", 19),
    ("954433", "mid", 14),
    ("96dc0c", "high", 9),
    ("97aa3b", "high", 9),
    ("98a1b3", "high", 6),
    ("9caea1", "low", 15),
    ("9ec2c6", "high", 23),
    ("9f7218", "mid", 14),
    ("a2910f", "mid", 17),
    ("a5d0f0", "mid", 28),
    ("a8725d", "mid", 10),
    ("a93c4d", "mid", 14),
    ("aa8dc5", "mid", 28),
    ("ab5c32", "mid", 17),
    ("afcb24", "high", 10),
    ("b1c9f8", "mid", 17),
    ("b34920", "mid", 10),
    ("b72701", "mid", 11),
    ("bccdd8", "low", 17),
    ("bcfdfc", "low", 14),
    ("c272b2", "high", 30),
    ("c2fd94", "mid", 10),
    ("c42430", "high", 19),
    ("c4a6df", "low", 17),
    ("c58e28", "high", 25),
    ("c7e77c", "mid", 25),
    ("c81c02", "mid", 14),
    ("cdd5eb", "mid", 17),
    ("d066e4", "mid", 17),
    ("d1f9b5", "low", 17),
    ("d3bd76", None, None),
    ("d60ebc", "high", 35),
    ("d83aeb", "mid", 14),
    ("d84128", "low", 28),
    ("d93f3a", "high", 14),
    ("da093f", "mid", 10),
    ("dcdc93", "mid", 16),
    ("e6817f", "high", 15),
    ("e829d7", "mid", 17),
    ("e86599", None, None),
    ("e9eec1", "high", 17),
    ("ec1eb6", "high", 24),
    ("ede05f", "high", 10),
    ("edfde6", "high", 19),
    ("ef3232", "high", 24),
    ("ef9ee9", "low", 10),
    ("f18da2", "low", 17),
    ("f3e708", "mid", 15),
    ("f3f7f9", "mid", 25),
    ("f9e0f3", "high", 15),
    ("fbd5bc", "high", 30),
    ("fd4818", "high", 22),
    ("fd9a21", "high", 10),
)

# The GT7 logos the tracks pointed at before, for a downgrade.
TRACK_LOGOS = (
    ("000971", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/000971-B75flT8v.png"),
    ("051834", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/051834-BK1vS4TT.png"),
    ("083de2", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/083de2-BAGcmPUI.png"),
    ("08df62", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/08df62-C045_y3b.png"),
    ("16ccbf", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/16ccbf-HZopm0Jc.png"),
    ("184eaa", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/184eaa-J2LzjAgq.png"),
    ("1d5980", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/1d5980-BtTwZ0Sf.png"),
    ("246f6d", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/246f6d-B2a8UX0a.png"),
    ("27adb9", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/27adb9-DCBqBoAB.png"),
    ("28b64f", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/28b64f-DwW557Cx.png"),
    ("2b352d", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/2b352d-D3Qc4hj4.png"),
    ("39f155", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/39f155-Dg_fFdVS.png"),
    ("4b2a08", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/4b2a08-Ba_IZ90g.png"),
    ("512b99", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/512b99-DMLHKmp_.png"),
    ("664e17", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/664e17-DkicWsJ5.png"),
    ("678583", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/678583-Clq7km73.png"),
    ("71bfba", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/71bfba-k6PRFKvP.png"),
    ("748156", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/748156-BVeffrVD.png"),
    ("8d9953", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/8d9953-CpR-SgHS.png"),
    ("971481", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/971481-BdMNGGxX.png"),
    ("9a42fb", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/9a42fb-ctw1_rUB.png"),
    ("a768c9", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/a768c9-D5wwglAF.png"),
    ("bbe708", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/bbe708-D-n15MKA.png"),
    ("c5de8a", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/c5de8a-DX9dzSPz.png"),
    ("c75e61", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/c75e61-DBxJ7RQM.png"),
    ("c81494", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/c81494-mSWpEt3H.png"),
    ("cea600", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/cea600-88VGMk4c.png"),
    ("d1f17e", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/d1f17e-BDsRccUh.png"),
    ("de15df", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/de15df-CaSkkU0R.png"),
    ("df54ec", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/df54ec-BTV8E4Ol.png"),
    ("e60841", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/e60841-DkNFRL37.png"),
    ("e6ef89", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/e6ef89-CkruxU9Z.png"),
    ("e9dd33", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/e9dd33-B7sGBTmw.png"),
    ("ee72eb", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/ee72eb--ow1Ep8G.png"),
    ("f2875b", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/f2875b-WIuCWeyA.png"),
    ("f3d2aa", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/f3d2aa-Bznbpc1M.png"),
    ("f8bd64", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/f8bd64-VsJVPuq0.png"),
    ("f99788", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/f99788-CkF30Q0q.png"),
    ("fb6d1f", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/fb6d1f-DDZuZmtt.png"),
    ("fd167d", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/fd167d-J52xhRm4.png"),
    ("fe330b", "https://www.gran-turismo.com/common/dist/gt7/tracklist/assets/fe330b-CkMt1pQe.png"),
)

# Every stored entity has its image in the `catalog` bucket by now.
IMAGE_FLAGS = (
    ("cars", "has_image"),
    ("manufacturers", "has_logo"),
    ("tracks", "has_logo"),
    ("track_layouts", "has_image"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for table, column in IMAGE_FLAGS:
        op.add_column(
            table,
            sa.Column(
                column, sa.Boolean(), server_default=sa.false(), nullable=False
            ),
        )
        op.execute(f"UPDATE {table} SET {column} = true")

    # The logo is in the bucket under the track's GT7 id.
    op.drop_constraint("ck_tracks_thumbnail_url_not_blank", "tracks")
    op.drop_column("tracks", "thumbnail_url")

    bop_enum = postgresql.ENUM(*BOP_VALUES, name="track_layout_bop")
    bop_enum.create(op.get_bind(), checkfirst=True)
    op.add_column(
        "track_layouts",
        sa.Column(
            "bop",
            postgresql.ENUM(
                *BOP_VALUES, name="track_layout_bop", create_type=False
            ),
            nullable=True,
        ),
    )
    op.add_column(
        "track_layouts", sa.Column("pit_stop_s", sa.Integer(), nullable=True)
    )
    op.create_check_constraint(
        "ck_track_layouts_pit_stop_s_positive",
        "track_layouts",
        "pit_stop_s > 0",
    )
    values = ", ".join(
        "('{}', {}, {})".format(
            layout,
            "NULL" if bop is None else f"'{bop}'::track_layout_bop",
            "NULL" if pit_stop_s is None else pit_stop_s,
        )
        for layout, bop, pit_stop_s in LAYOUT_DETAILS
    )
    op.execute(
        "UPDATE track_layouts AS l SET bop = v.bop, pit_stop_s = v.pit_stop_s"
        f" FROM (VALUES {values}) AS v (layout, bop, pit_stop_s)"
        " WHERE l.external_id = v.layout"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "ck_track_layouts_pit_stop_s_positive", "track_layouts"
    )
    op.drop_column("track_layouts", "pit_stop_s")
    op.drop_column("track_layouts", "bop")
    postgresql.ENUM(name="track_layout_bop").drop(
        op.get_bind(), checkfirst=True
    )

    op.add_column("tracks", sa.Column("thumbnail_url", sa.Text()))
    values = ", ".join(f"('{track}', '{url}')" for track, url in TRACK_LOGOS)
    op.execute(
        "UPDATE tracks AS t SET thumbnail_url = v.url"
        f" FROM (VALUES {values}) AS v (track, url)"
        " WHERE t.external_id = v.track"
    )
    op.alter_column("tracks", "thumbnail_url", nullable=False)
    op.create_check_constraint(
        "ck_tracks_thumbnail_url_not_blank",
        "tracks",
        "char_length(btrim(thumbnail_url)) > 0",
    )

    for table, column in IMAGE_FLAGS:
        op.drop_column(table, column)
