from datetime import datetime

from pydantic import BaseModel

from app.core.schemas.base import BaseDTO, IDMixin
from app.manufacturer_sync_changes.enums import ManufacturerSyncChangeKind
from app.manufacturers.enums import Country, Region
from app.manufacturers.schemas import ManufacturerPublicDTO


class ManufacturerSyncChangeViewDTO(IDMixin, BaseDTO):
    kind: ManufacturerSyncChangeKind
    created_at: datetime
    # GT7's values.
    external_id: int
    brand: str
    country: Country | None
    # Derived from GT7's values as for a stored manufacturer.
    region: Region | None
    logo_url: str
    # The stored manufacturer the change is about; None for `create`.
    manufacturer: ManufacturerPublicDTO | None


class ManufacturerSyncApproveDTO(BaseModel):
    # The admin's country: required for a new manufacturer GT7 gives none,
    # and it overrides GT7's otherwise.
    country: Country | None = None
