"""time at start as an enum, filled for every stored layout

Revision ID: b3e7f1a9c5d2
Revises: a7d2c5e9f3b1
Create Date: 2026-10-28 12:00:00.000000

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b3e7f1a9c5d2"
down_revision: Union[str, Sequence[str], None] = "a7d2c5e9f3b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# In the order of the day, so the enum sorts and ranges by it.
TIME_AT_START_VALUES = (
    "early_dawn",
    "dawn",
    "sunrise",
    "early_morning",
    "late_morning",
    "afternoon",
    "evening",
    "sunset",
    "twilight",
    "night",
    "midnight",
)

# The first and the last time a custom race on every stored layout can start
# at, by its GT7 id, as GTPlanet's "Time and Weather Settings for All Tracks
# and Layouts" lists them (edited 2026-07-08); every time between is offered
# too. Nürburgring Endurance II and Nordschleife Tourist, which it does not
# list, take Nordschleife's.
LAYOUT_TIMES_AT_START = (
    ("02e205", "dawn", "night"),
    ("041ba3", "sunrise", "night"),
    ("0457d4", "dawn", "night"),
    ("092b5e", "dawn", "night"),
    ("101516", "early_dawn", "twilight"),
    ("1095b7", "sunrise", "night"),
    ("12ceac", "sunrise", "twilight"),
    ("131d9e", "dawn", "night"),
    ("14872f", "early_dawn", "midnight"),
    ("154e68", "early_dawn", "night"),
    ("19fb71", "sunrise", "night"),
    ("1a1157", "sunrise", "night"),
    ("1d0c5e", "dawn", "night"),
    ("1d6a80", "early_morning", "night"),
    ("1fb373", "dawn", "night"),
    ("2066d9", "early_morning", "sunset"),
    ("24f937", "dawn", "night"),
    ("26514b", "dawn", "night"),
    ("26e1df", "early_dawn", "night"),
    ("297b7f", "early_morning", "sunset"),
    ("2c2c67", "dawn", "night"),
    ("31acde", "sunrise", "twilight"),
    ("341218", "dawn", "night"),
    ("36a3db", "sunrise", "night"),
    ("381321", "early_morning", "night"),
    ("38d7ae", "early_morning", "evening"),
    ("394c28", "early_morning", "sunset"),
    ("3a0fe1", "early_morning", "sunset"),
    ("3bee8b", "early_morning", "night"),
    ("3c4be1", "early_morning", "evening"),
    ("3f4c16", "early_morning", "sunset"),
    ("40e254", "early_dawn", "night"),
    ("42ea84", "dawn", "night"),
    ("4414cb", "sunrise", "night"),
    ("44b0a2", "early_dawn", "night"),
    ("45e222", "early_morning", "twilight"),
    ("46b3d9", "sunrise", "twilight"),
    ("46d3f1", "early_dawn", "midnight"),
    ("4ff578", "early_morning", "sunset"),
    ("53f1ef", "dawn", "night"),
    ("592211", "sunrise", "twilight"),
    ("59f32b", "early_dawn", "night"),
    ("5aeb53", "early_dawn", "midnight"),
    ("5ba087", "sunrise", "twilight"),
    ("5c21c8", "sunrise", "night"),
    ("5f2207", "sunrise", "twilight"),
    ("60d74b", "early_dawn", "night"),
    ("62b62e", "early_morning", "sunset"),
    ("630793", "early_morning", "sunset"),
    ("65e108", "sunrise", "twilight"),
    ("6bf104", "dawn", "night"),
    ("6cdd45", "early_morning", "twilight"),
    ("6d5688", "dawn", "night"),
    ("6dfca5", "dawn", "night"),
    ("6e378b", "sunrise", "night"),
    ("6e659a", "early_dawn", "midnight"),
    ("71b4d8", "sunrise", "twilight"),
    ("779efe", "early_dawn", "midnight"),
    ("7828c0", "early_morning", "sunset"),
    ("795ed4", "early_morning", "twilight"),
    ("802508", "dawn", "night"),
    ("80ef82", "early_dawn", "midnight"),
    ("81f860", "dawn", "night"),
    ("890aef", "dawn", "night"),
    ("893d93", "sunrise", "night"),
    ("89bb71", "dawn", "night"),
    ("8d429d", "dawn", "night"),
    ("8dd16b", "sunrise", "twilight"),
    ("940193", "dawn", "night"),
    ("954433", "sunrise", "night"),
    ("96dc0c", "early_dawn", "night"),
    ("97aa3b", "early_dawn", "night"),
    ("98a1b3", "dawn", "night"),
    ("9caea1", "early_morning", "night"),
    ("9ec2c6", "early_morning", "sunset"),
    ("9f7218", "sunrise", "night"),
    ("a2910f", "sunrise", "twilight"),
    ("a5d0f0", "early_morning", "night"),
    ("a8725d", "sunrise", "night"),
    ("a93c4d", "sunrise", "night"),
    ("aa8dc5", "early_morning", "night"),
    ("ab5c32", "sunrise", "twilight"),
    ("afcb24", "early_dawn", "midnight"),
    ("b1c9f8", "early_morning", "sunset"),
    ("b34920", "sunrise", "night"),
    ("b72701", "early_morning", "sunset"),
    ("bccdd8", "sunrise", "twilight"),
    ("bcfdfc", "early_morning", "evening"),
    ("c272b2", "early_dawn", "midnight"),
    ("c2fd94", "sunrise", "night"),
    ("c42430", "dawn", "night"),
    ("c4a6df", "early_morning", "sunset"),
    ("c58e28", "early_dawn", "midnight"),
    ("c7e77c", "dawn", "night"),
    ("c81c02", "sunrise", "night"),
    ("cdd5eb", "sunrise", "twilight"),
    ("d066e4", "early_morning", "sunset"),
    ("d1f9b5", "early_morning", "sunset"),
    ("d3bd76", "early_dawn", "midnight"),
    ("d60ebc", "early_dawn", "midnight"),
    ("d83aeb", "dawn", "night"),
    ("d84128", "early_morning", "night"),
    ("d93f3a", "early_dawn", "midnight"),
    ("da093f", "early_dawn", "midnight"),
    ("dcdc93", "early_dawn", "midnight"),
    ("e6817f", "early_morning", "sunset"),
    ("e829d7", "early_morning", "sunset"),
    ("e86599", "early_morning", "twilight"),
    ("e9eec1", "early_morning", "sunset"),
    ("ec1eb6", "early_dawn", "midnight"),
    ("ede05f", "sunrise", "twilight"),
    ("edfde6", "dawn", "night"),
    ("ef3232", "early_dawn", "midnight"),
    ("ef9ee9", "dawn", "night"),
    ("f18da2", "dawn", "twilight"),
    ("f3e708", "dawn", "night"),
    ("f3f7f9", "dawn", "night"),
    ("f9e0f3", "early_morning", "sunset"),
    ("fbd5bc", "early_dawn", "midnight"),
    ("fd4818", "early_dawn", "midnight"),
    ("fd9a21", "early_dawn", "midnight"),
)

# The old values are the new ones capitalised, with spaces for underscores:
# 'Early dawn' is early_dawn.
OLD_TO_NEW = "lower(replace({}, ' ', '_'))"
NEW_TO_OLD = "upper(left({0}, 1)) || replace(substr({0}, 2), '_', ' ')"


def upgrade() -> None:
    """Upgrade schema."""
    values = ", ".join(f"'{v}'" for v in TIME_AT_START_VALUES)
    op.execute(f"CREATE TYPE time_at_start AS ENUM ({values})")

    # A USING expression may not hold a subquery, so the array goes through
    # a string to be converted.
    op.drop_constraint("ck_track_layouts_time_at_start_valid", "track_layouts")
    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start DROP DEFAULT"
    )
    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start"
        " TYPE time_at_start[] USING string_to_array("
        + OLD_TO_NEW.format("array_to_string(time_at_start, ',')")
        + ", ',')::time_at_start[]"
    )
    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start"
        " SET DEFAULT '{}'"
    )

    op.drop_constraint(
        "ck_tournament_stage_sessions_start_time_valid",
        "tournament_stage_sessions",
    )
    op.execute(
        "ALTER TABLE tournament_stage_sessions ALTER COLUMN start_time"
        " TYPE time_at_start USING "
        + OLD_TO_NEW.format("start_time")
        + "::time_at_start"
    )

    values = ", ".join(
        f"('{layout}', '{first}', '{last}')"
        for layout, first, last in LAYOUT_TIMES_AT_START
    )
    op.execute(
        "UPDATE track_layouts AS l SET time_at_start ="
        " enum_range(v.first::time_at_start, v.last::time_at_start)"
        f" FROM (VALUES {values}) AS v (layout, first, last)"
        " WHERE l.external_id = v.layout"
    )


def downgrade() -> None:
    """Downgrade schema."""
    old_values = ", ".join(
        "'{}'".format(v[0].upper() + v[1:].replace("_", " "))
        for v in TIME_AT_START_VALUES
    )

    op.execute(
        "ALTER TABLE tournament_stage_sessions ALTER COLUMN start_time"
        " TYPE text USING " + NEW_TO_OLD.format("start_time::text")
    )
    op.create_check_constraint(
        "ck_tournament_stage_sessions_start_time_valid",
        "tournament_stage_sessions",
        f"start_time IN ({old_values})",
    )

    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start DROP DEFAULT"
    )
    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start"
        " TYPE text[] USING '{}'"
    )
    op.execute(
        "ALTER TABLE track_layouts ALTER COLUMN time_at_start"
        " SET DEFAULT '{}'"
    )
    op.create_check_constraint(
        "ck_track_layouts_time_at_start_valid",
        "track_layouts",
        f"time_at_start <@ ARRAY[{old_values}]::text[]",
    )

    op.execute("DROP TYPE time_at_start")
