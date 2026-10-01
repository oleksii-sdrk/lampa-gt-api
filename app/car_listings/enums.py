from enum import StrEnum


class ListingDealership(StrEnum):
    USED = "used"
    LEGENDARY = "legendary"


class ListingStatus(StrEnum):
    NORMAL = "normal"
    LIMITED = "limited"
    SOLDOUT = "soldout"
