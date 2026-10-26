from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeFloat,
    NonNegativeInt,
    PositiveInt,
)

from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.schemas.base import NonEmptyString
from app.manufacturers.enums import Country

# --- Raw wire shapes ---------------------------------------------------
# Only the fields the mapping reads. Numbers come from the `*_v` fields, which
# do not depend on the locale's formatting; -1 there means "unknown".


class RawCarDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    manufacturer_id: str = Field(alias="manufacturerId")
    country_id: str = Field(alias="countryId")
    name_short: str = Field(alias="nameShort")
    name_long: str = Field(alias="nameLong")
    car_class: str = Field(alias="carClass")
    performance_point: str = Field(alias="performancePoint")
    drive_train: str = Field(alias="driveTrain")
    aspiration: int = Field(alias="aspiration_v")
    # "<power> / <rpm>" and "<torque> / <rpm>": the only source of the rpm.
    max_power: str = Field(alias="maxPower")
    max_torque: str = Field(alias="maxTorque")
    power: float = Field(alias="power_v")
    torque: float = Field(alias="torque_v")
    # "1998", "654x2" (cc of one engine x engines) or "-1".
    displacement: str = Field(alias="displacement_v")
    weight: float = Field(alias="weight_v")
    length: float = Field(alias="length_v")
    width: float = Field(alias="width_v")
    height: float = Field(alias="height_v")


class RawTunerDTO(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str


class RawCatalogDTO(BaseModel):
    cars: dict[str, RawCarDTO]
    tuners: dict[str, RawTunerDTO]


# --- Mapped shapes -----------------------------------------------------
# What GT7 says about a manufacturer or a car, in the database's terms. Only
# the fields GT7 owns: price, archiving and the rest are the admin's.


class Gt7ManufacturerDTO(BaseModel):
    external_id: PositiveInt
    brand: NonEmptyString
    # GT7 has no country for some manufacturers ("Others").
    country: Country | None


class Gt7CarDTO(BaseModel):
    external_id: PositiveInt
    manufacturer_external_id: PositiveInt
    model: NonEmptyString
    pp: NonNegativeFloat
    group: CarGroup | None
    is_vgt: bool
    drivetrain: DriveTrain | None
    aspiration: Aspiration | None
    displacement: NonNegativeInt | None
    engines: PositiveInt
    hp_power: NonNegativeInt | None
    hp_power_rpm: NonNegativeInt | None
    max_torque: NonNegativeFloat | None
    max_torque_rpm: NonNegativeInt | None
    weight: NonNegativeInt | None
    length: NonNegativeInt | None
    width: NonNegativeInt | None
    height: NonNegativeInt | None
