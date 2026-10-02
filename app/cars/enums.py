from enum import StrEnum


class CarGroup(StrEnum):
    GR_1 = "1"
    GR_2 = "2"
    GR_3 = "3"
    GR_4 = "4"
    GR_B = "B"
    GR_C = "C"
    GR_N = "N"
    GR_X = "X"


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
    EV = "EV (Electric Vehicle)"
    NA = "NA (Naturally Aspirated)"
    SC = "SC (Supercharger)"
    TC = "TC (Turbocharger)"
    TC_SC = "TC + SC"
