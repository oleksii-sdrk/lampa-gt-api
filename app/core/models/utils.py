from enum import StrEnum

import sqlalchemy as sa


def enum_column(enum: type[StrEnum], name: str) -> sa.Enum:
    """Column type for a native PG enum whose type is created in a migration."""
    return sa.Enum(
        enum,
        name=name,
        create_type=False,
        values_callable=lambda e: [m.value for m in e],
    )


def text_array_literal(enum: type[StrEnum]) -> str:
    """SQL `text[]` literal of all enum values, for `col <@ ...` CHECKs."""
    return "ARRAY[" + ", ".join(f"'{m.value}'" for m in enum) + "]::text[]"
