from uuid import UUID

from pydantic import AliasPath, BaseModel, Field

from app.car_sync_changes.enums import CarSyncChangeKind
from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.schemas.base import BaseDTO
from app.gt7_catalog.schemas import Gt7CarDTO, Gt7ManufacturerDTO
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind
from app.manufacturers.enums import Country

# --- Stored rows, as the sync compares them ----------------------------


class StoredManufacturerDTO(BaseDTO):
    id: UUID
    external_id: int
    brand: str
    country: Country


class StoredCarDTO(BaseDTO):
    id: UUID
    external_id: int
    is_archived: bool
    # The GT7 fields, named as in Gt7CarDTO.
    manufacturer_external_id: int = Field(
        validation_alias=AliasPath("manufacturer", "external_id")
    )
    model: str
    pp: float
    group: CarGroup | None
    is_vgt: bool
    drivetrain: DriveTrain | None
    aspiration: Aspiration | None
    displacement: int | None
    engines: int
    hp_power: int | None
    hp_power_rpm: int | None
    max_torque: float | None
    max_torque_rpm: int | None
    weight: int | None
    length: int | None
    width: int | None
    height: int | None


# --- Planned changes ---------------------------------------------------


class ManufacturerSyncChangePlan(BaseModel):
    kind: ManufacturerSyncChangeKind
    manufacturer_id: UUID | None
    snapshot: Gt7ManufacturerDTO


class CarSyncChangePlan(BaseModel):
    kind: CarSyncChangeKind
    car_id: UUID | None
    external_id: int
    # None only for `archive`: the car is gone from GT7.
    snapshot: Gt7CarDTO | None


# --- Response ----------------------------------------------------------


class CatalogSyncStatsDTO(BaseModel):
    """How many changes of each kind wait for the admin now."""

    manufacturers: dict[ManufacturerSyncChangeKind, int]
    cars: dict[CarSyncChangeKind, int]
