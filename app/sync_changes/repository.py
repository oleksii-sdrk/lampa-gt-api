from sqlalchemy import CompoundSelect, ScalarSelect, func, select, union

from app.car_sync_changes.model import CarSyncChange
from app.cars.model import Car
from app.core.db.session import DBSessionDep
from app.core.models.base import Base
from app.manufacturer_sync_changes.model import ManufacturerSyncChange
from app.manufacturers.model import Manufacturer
from app.sync_changes.schemas import (
    CarSyncSummaryDTO,
    SyncSummaryDTO,
    TrackSyncSummaryDTO,
)
from app.track_layout_sync_changes.model import TrackLayoutSyncChange
from app.track_layouts.model import TrackLayout
from app.track_sync_changes.model import TrackSyncChange
from app.tracks.model import Track


def _count(model: type[Base]) -> ScalarSelect[int]:
    return select(func.count()).select_from(model).scalar_subquery()


def _count_distinct(keys: CompoundSelect) -> ScalarSelect[int]:
    return select(func.count()).select_from(keys.subquery()).scalar_subquery()


# The manufacturers with changes, by GT7 id. A change of a stored car counts
# for the manufacturer the car has now, as the list shows it until the change
# is approved; a new car for the one GT7 gives it.
def _manufacturers_with_changes() -> CompoundSelect:
    of_cars = (
        select(
            func.coalesce(
                Manufacturer.external_id,
                CarSyncChange.manufacturer_external_id,
            )
        )
        .select_from(CarSyncChange)
        .outerjoin(Car, Car.id == CarSyncChange.car_id)
        .outerjoin(Manufacturer, Manufacturer.id == Car.manufacturer_id)
    )

    return union(select(ManufacturerSyncChange.external_id), of_cars)


# The tracks with changes, by GT7 id, the same way: a stored layout counts for
# its track, a new one for the track GT7 gives it.
def _tracks_with_changes() -> CompoundSelect:
    of_layouts = (
        select(
            func.coalesce(
                Track.external_id,
                TrackLayoutSyncChange.track_external_id,
            )
        )
        .select_from(TrackLayoutSyncChange)
        .outerjoin(
            TrackLayout,
            TrackLayout.id == TrackLayoutSyncChange.track_layout_id,
        )
        .outerjoin(Track, Track.id == TrackLayout.track_id)
    )

    return union(select(TrackSyncChange.external_id), of_layouts)


class SyncChangeRepository:
    def __init__(self, db: DBSessionDep):
        self._db = db

    async def get_summary(self) -> SyncSummaryDTO:
        stmt = select(
            _count_distinct(_manufacturers_with_changes()),
            _count(ManufacturerSyncChange) + _count(CarSyncChange),
            _count_distinct(_tracks_with_changes()),
            _count(TrackSyncChange) + _count(TrackLayoutSyncChange),
        )
        manufacturers, car_changes, tracks, track_changes = (
            await self._db.execute(stmt)
        ).one()

        return SyncSummaryDTO(
            cars=CarSyncSummaryDTO(
                manufacturers=manufacturers, changes=car_changes
            ),
            tracks=TrackSyncSummaryDTO(tracks=tracks, changes=track_changes),
        )
