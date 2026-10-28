from enum import StrEnum


class TrackLayoutSyncChangeKind(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    # The layout is gone from GT7.
    ARCHIVE = "archive"
    # An archived layout is in GT7 again.
    RESTORE = "restore"
