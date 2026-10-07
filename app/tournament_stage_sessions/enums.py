from enum import StrEnum


class TyreClass(StrEnum):
    COMFORT = "comfort"
    SPORT = "sport"
    RACING = "racing"


class TyreCompound(StrEnum):
    SOFT = "soft"
    MEDIUM = "medium"
    HARD = "hard"


class DurationKind(StrEnum):
    LAP = "lap"
    MINUTE = "minute"


class PenaltyKind(StrEnum):
    OFF = "off"
    WEAK = "weak"
    STRONG = "strong"


class StartType(StrEnum):
    GRID = "grid"
    GRID_FALSE_START_CHECK = "grid_false_start_check"
    ROLLING = "rolling"
