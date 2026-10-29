from pydantic import BaseModel


class CarSyncSummaryDTO(BaseModel):
    # Manufacturers with a change of their own or of one of their cars.
    manufacturers: int
    changes: int


class TrackSyncSummaryDTO(BaseModel):
    # Tracks that are new or have a change of one of their layouts.
    tracks: int
    changes: int


class SyncSummaryDTO(BaseModel):
    """What the last syncs staged and still waits for the admin, counted by
    what the lists show with changes and by the changes themselves."""

    cars: CarSyncSummaryDTO
    tracks: TrackSyncSummaryDTO
