from enum import StrEnum


# Balance of Performance a layout is run with.
class Bop(StrEnum):
    LOW = "low"
    MID = "mid"
    HIGH = "high"


class TimeAtStart(StrEnum):
    EARLY_DAWN = "Early dawn"
    DAWN = "Dawn"
    SUNRISE = "Sunrise"
    EARLY_MORNING = "Early morning"
    LATE_MORNING = "Late morning"
    AFTERNOON = "Afternoon"
    EVENING = "Evening"
    SUNSET = "Sunset"
    TWILIGHT = "Twilight"
    NIGHT = "Night"
    MIDNIGHT = "Midnight"
