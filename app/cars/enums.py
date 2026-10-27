from enum import StrEnum


class CarGroup(StrEnum):
    GR_1 = "1"
    GR_2 = "2"
    GR_3 = "3"
    GR_4 = "4"
    GR_B = "B"


class CarCategory(StrEnum):
    ROAD = "road"
    GROUP = "group"
    VGT = "vgt"


class DriveTrain(StrEnum):
    FF = "FF"
    FR = "FR"
    RR = "RR"
    MR = "MR"
    AWD = "4WD"


class Aspiration(StrEnum):
    EV = "EV"
    NA = "NA"
    SC = "SC"
    TC = "TC"
    TC_SC = "TC + SC"
