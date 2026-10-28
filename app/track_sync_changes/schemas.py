from datetime import datetime

from pydantic import BaseModel

from app.core.schemas.base import BaseDTO, IDMixin, NonEmptyString
from app.tracks.enums import TrackCountry


class TrackSyncChangeViewDTO(IDMixin, BaseDTO):
    created_at: datetime
    # GT7's values; the name is a suggestion.
    external_id: str
    name: str
    country: TrackCountry | None
    logo_url: str | None


class TrackSyncApproveDTO(BaseModel):
    # The admin's, overriding GT7's suggestion when sent.
    name: NonEmptyString | None = None
    # Required for a track GT7 gives no known country; overrides GT7's
    # otherwise.
    country: TrackCountry | None = None
