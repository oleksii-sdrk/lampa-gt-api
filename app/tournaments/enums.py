from enum import StrEnum


class TournamentStatus(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class DamageLevel(StrEnum):
    OFF = "off"
    LIGHT = "light"
    HEAVY = "heavy"


class SlipstreamLevel(StrEnum):
    OFF = "off"
    WEAK = "weak"
    REALISTIC = "realistic"
    STRONG = "strong"


class TournamentTag(StrEnum):
    ROAD = "#road"
    GROUP = "#group"
    TUNING = "#tuning"
    BOP = "#BoP"
    MANUFACTURE = "#manufacture"
