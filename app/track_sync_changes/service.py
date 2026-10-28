from collections.abc import Sequence
from uuid import UUID

from app.images.kinds import TRACK_LOGO
from app.images.service import ImageService
from app.track_sync_changes.exceptions import (
    TrackCountryRequiredError,
    TrackSyncChangeNotFoundError,
)
from app.track_sync_changes.model import TrackSyncChange
from app.track_sync_changes.repository import TrackSyncChangeRepository
from app.track_sync_changes.schemas import (
    TrackSyncApproveDTO,
    TrackSyncChangeViewDTO,
)
from app.tracks.schemas import TrackCreateDTO, TrackReadDTO
from app.tracks.service import TrackRepositoryABC


class TrackSyncChangeService:
    """Approving creates the staged track through the tracks' own
    repository, so its rules (a unique external id) apply as to a manual
    one, and takes GT7's logo into the catalog bucket along. Approved or
    rejected, the change goes."""

    def __init__(
        self,
        changes: TrackSyncChangeRepository,
        tracks: TrackRepositoryABC,
        images: ImageService,
    ):
        self._changes = changes
        self._tracks = tracks
        self._images = images

    async def get_many(self) -> list[TrackSyncChangeViewDTO]:
        rows = await self._changes.get_many()
        return [TrackSyncChangeViewDTO.model_validate(row) for row in rows]

    async def _get_one(self, id: UUID) -> TrackSyncChange:
        change = await self._changes.get_one(id=id)

        if change is None:
            raise TrackSyncChangeNotFoundError()

        return change

    async def _apply(
        self, change: TrackSyncChange, payload: TrackSyncApproveDTO
    ) -> TrackReadDTO:
        country = payload.country or change.country

        if country is None:
            raise TrackCountryRequiredError()

        row = await self._tracks.create_one(
            payload=TrackCreateDTO(
                external_id=change.external_id,
                name=payload.name or change.name,
                country=country,
            )
        )
        if change.logo_url:
            await self._images.copy_from(TRACK_LOGO, row, change.logo_url)

        await self._changes.delete(change)
        return TrackReadDTO.model_validate(row)

    async def approve_one(
        self, *, id: UUID, payload: TrackSyncApproveDTO
    ) -> TrackReadDTO:
        return await self._apply(await self._get_one(id), payload)

    async def approve_many(self, *, ids: Sequence[UUID]) -> list[TrackReadDTO]:
        """All or none, with GT7's names: the request's transaction rolls
        back on the first one that fails, e.g. a track GT7 gives no known
        country."""
        return [
            await self._apply(change, TrackSyncApproveDTO())
            for change in await self._changes.get_many(ids=ids)
        ]

    async def reject_one(self, *, id: UUID) -> TrackSyncChangeViewDTO:
        change = await self._get_one(id)
        rejected = TrackSyncChangeViewDTO.model_validate(change)
        await self._changes.delete(change)
        return rejected

    async def reject_many(
        self, *, ids: Sequence[UUID]
    ) -> list[TrackSyncChangeViewDTO]:
        rejected: list[TrackSyncChangeViewDTO] = []

        for change in await self._changes.get_many(ids=ids):
            rejected.append(TrackSyncChangeViewDTO.model_validate(change))
            await self._changes.delete(change)

        return rejected
