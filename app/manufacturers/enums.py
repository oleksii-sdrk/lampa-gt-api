from enum import StrEnum


class Country(StrEnum):
    AT = "at"
    CN = "cn"
    CZ = "cz"
    DE = "de"
    FR = "fr"
    GB = "gb"
    IT = "it"
    JP = "jp"
    KR = "kr"
    SE = "se"
    US = "us"


class Region(StrEnum):
    EUROPE = "Europe"
    ASIA = "Asia"
    AMERICA = "America"


COUNTRY_TO_REGION: dict[Country, Region] = {
    Country.AT: Region.EUROPE,
    Country.CZ: Region.EUROPE,
    Country.DE: Region.EUROPE,
    Country.FR: Region.EUROPE,
    Country.GB: Region.EUROPE,
    Country.IT: Region.EUROPE,
    Country.SE: Region.EUROPE,
    Country.CN: Region.ASIA,
    Country.JP: Region.ASIA,
    Country.KR: Region.ASIA,
    Country.US: Region.AMERICA,
}
