from datetime import datetime

from pydantic import BaseModel, NonNegativeInt

from app.car_sync_changes.enums import CarSyncChangeKind
from app.cars.enums import Aspiration, CarGroup, DriveTrain
from app.core.schemas.base import BaseDTO, IDMixin
from app.views.cars import CarViewDTO


class CarSyncChangeViewDTO(IDMixin, BaseDTO):
    kind: CarSyncChangeKind
    created_at: datetime
    external_id: int
    # GT7's snapshot of the car; all None for `archive`.
    manufacturer_external_id: int | None
    model: str | None
    pp: float | None
    group: CarGroup | None
    is_vgt: bool | None
    drivetrain: DriveTrain | None
    aspiration: Aspiration | None
    displacement: int | None
    hp_power: int | None
    hp_power_rpm: int | None
    max_torque: float | None
    max_torque_rpm: int | None
    weight: int | None
    length: int | None
    width: int | None
    height: int | None
    # The stored car the change is about; None for `create`.
    car: CarViewDTO | None


class CarSyncApproveDTO(BaseModel):
    # GT7 has no prices: the admin's, when sent, is stored with the change.
    price: NonNegativeInt | None = None
