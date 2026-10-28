from enum import StrEnum


# Balance of Performance a layout is run with.
class Bop(StrEnum):
    LOW = "low"
    MID = "mid"
    HIGH = "high"


# GT7's "Timeframe" of a race, in the order of the day.
class TimeAtStart(StrEnum):
    EARLY_DAWN = "early_dawn"
    DAWN = "dawn"
    SUNRISE = "sunrise"
    EARLY_MORNING = "early_morning"
    LATE_MORNING = "late_morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"
    SUNSET = "sunset"
    TWILIGHT = "twilight"
    NIGHT = "night"
    MIDNIGHT = "midnight"
