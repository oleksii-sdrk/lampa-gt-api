from enum import StrEnum


class CarSyncChangeKind(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    # The car is gone from GT7.
    ARCHIVE = "archive"
    # An archived car is in GT7 again.
    RESTORE = "restore"
