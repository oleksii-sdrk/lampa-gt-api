from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.track_layout_sync_changes.model import TrackLayoutSyncChange
from app.track_layouts.model import TrackLayout
from app.track_sync.schemas import (
    StoredTrackDTO,
    StoredTrackLayoutDTO,
    TrackLayoutSyncChangePlan,
    TrackSyncChangePlan,
)
from app.track_sync_changes.model import TrackSyncChange
from app.tracks.model import Track


class TrackSyncRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_tracks(self) -> list[StoredTrackDTO]:
        rows = (await self._db.scalars(select(Track))).all()
        return [StoredTrackDTO.model_validate(row) for row in rows]

    async def get_track_layouts(self) -> list[StoredTrackLayoutDTO]:
        # Archived ones too: a layout back in GT7 is to be restored.
        rows = (await self._db.scalars(select(TrackLayout))).all()
        return [StoredTrackLayoutDTO.model_validate(row) for row in rows]

    async def replace_changes(
        self,
        *,
        tracks: Sequence[TrackSyncChangePlan],
        layouts: Sequence[TrackLayoutSyncChangePlan],
    ) -> None:
        """The changes waiting for the admin become exactly these: whatever an
        earlier sync left is either planned again or no longer true."""
        await self._db.execute(delete(TrackSyncChange))
        await self._db.execute(delete(TrackLayoutSyncChange))

        self._db.add_all(
            TrackSyncChange(
                **plan.snapshot.model_dump(), logo_url=plan.logo_url
            )
            for plan in tracks
        )
        self._db.add_all(
            TrackLayoutSyncChange(
                kind=plan.kind,
                track_layout_id=plan.track_layout_id,
                external_id=plan.external_id,
                **(
                    plan.snapshot.model_dump(exclude={"external_id"})
                    if plan.snapshot
                    else {}
                ),
            )
            for plan in layouts
        )
        await self._db.flush()
