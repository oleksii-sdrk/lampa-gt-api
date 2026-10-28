from collections.abc import Sequence
from uuid import UUID

from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind
from app.track_layout_sync_changes.exceptions import (
    TrackLayoutCreateNeedsOwnApprovalError,
    TrackLayoutSyncChangeNotFoundError,
    TrackLayoutTrackNotApprovedError,
)
from app.track_layout_sync_changes.model import TrackLayoutSyncChange
from app.track_layout_sync_changes.repository import (
    TrackLayoutSyncChangeRepository,
)
from app.track_layout_sync_changes.schemas import (
    TrackLayoutSyncApproveDTO,
    TrackLayoutSyncChangeViewDTO,
)
from app.track_layouts.exceptions import TrackLayoutNotFoundError
from app.track_layouts.model import TrackLayout
from app.track_layouts.schemas import (
    TrackLayoutCreateDTO,
    TrackLayoutReadDTO,
    TrackLayoutUpdateDTO,
)
from app.track_layouts.service import TrackLayoutRepositoryABC

# The snapshot as a stored layout's fields: a stored layout keeps its name,
# and its track never moves.
_SNAPSHOT_FIELDS = (
    "length_m",
    "straight_m",
    "elevation_gap_m",
    "corner_count",
)


class TrackLayoutSyncChangeService:
    """Approving writes a staged change into `track_layouts` through the
    layouts' own repository, so its rules apply as to a manual edit. GT7 has
    no map of a layout: that is uploaded once it is stored. Approved or
    rejected, the change goes."""

    def __init__(
        self,
        changes: TrackLayoutSyncChangeRepository,
        layouts: TrackLayoutRepositoryABC,
    ):
        self._changes = changes
        self._layouts = layouts

    async def get_many(self) -> list[TrackLayoutSyncChangeViewDTO]:
        rows = await self._changes.get_many()
        return [TrackLayoutSyncChangeViewDTO.model_validate(r) for r in rows]

    async def _get_one(self, id: UUID) -> TrackLayoutSyncChange:
        change = await self._changes.get_one(id=id)

        if change is None:
            raise TrackLayoutSyncChangeNotFoundError()

        return change

    def _snapshot(self, change: TrackLayoutSyncChange) -> dict[str, object]:
        return {name: getattr(change, name) for name in _SNAPSHOT_FIELDS}

    async def _create(
        self, change: TrackLayoutSyncChange, admin: dict[str, object]
    ) -> TrackLayout:
        # A new track has to be approved first.
        track_id = (
            await self._changes.get_track_id(
                external_id=change.track_external_id
            )
            if change.track_external_id is not None
            else None
        )

        if track_id is None:
            raise TrackLayoutTrackNotApprovedError()

        return await self._layouts.create_one(
            payload=TrackLayoutCreateDTO.model_validate(
                {
                    "external_id": change.external_id,
                    "track_id": track_id,
                    "name": change.name,
                    **self._snapshot(change),
                    **admin,
                }
            )
        )

    async def _patch(
        self, change: TrackLayoutSyncChange, values: dict[str, object]
    ) -> TrackLayout:
        # A change that is not a create always points at a stored layout (a
        # CHECK says so); deleting that would have taken the change with it.
        row = (
            await self._layouts.update_one(
                id=change.track_layout_id,
                payload=TrackLayoutUpdateDTO.model_validate(values),
            )
            if change.track_layout_id
            else None
        )
        if row is None:
            raise TrackLayoutNotFoundError()

        return row

    async def _apply(
        self, change: TrackLayoutSyncChange, payload: TrackLayoutSyncApproveDTO
    ) -> TrackLayoutReadDTO:
        # The admin's values go along only when they were sent.
        admin = payload.model_dump(include=payload.model_fields_set)

        match change.kind:
            case TrackLayoutSyncChangeKind.CREATE:
                row = await self._create(change, admin)
            case TrackLayoutSyncChangeKind.UPDATE:
                row = await self._patch(
                    change, {**self._snapshot(change), **admin}
                )
            case TrackLayoutSyncChangeKind.ARCHIVE:
                row = await self._patch(change, {"is_archived": True, **admin})
            case TrackLayoutSyncChangeKind.RESTORE:
                row = await self._patch(
                    change,
                    {**self._snapshot(change), "is_archived": False, **admin},
                )

        await self._changes.delete(change)
        return TrackLayoutReadDTO.model_validate(row)

    async def approve_one(
        self, *, id: UUID, payload: TrackLayoutSyncApproveDTO
    ) -> TrackLayoutReadDTO:
        return await self._apply(await self._get_one(id), payload)

    async def approve_many(
        self, *, ids: Sequence[UUID]
    ) -> list[TrackLayoutReadDTO]:
        """All or none, and never a new layout: each of those is approved on
        its own, so that the admin sees to its name, BoP and the rest GT7
        does not have."""
        changes = await self._changes.get_many(ids=ids)

        if any(c.kind == TrackLayoutSyncChangeKind.CREATE for c in changes):
            raise TrackLayoutCreateNeedsOwnApprovalError()

        return [
            await self._apply(change, TrackLayoutSyncApproveDTO())
            for change in changes
        ]

    async def reject_one(self, *, id: UUID) -> TrackLayoutSyncChangeViewDTO:
        change = await self._get_one(id)
        rejected = TrackLayoutSyncChangeViewDTO.model_validate(change)
        await self._changes.delete(change)
        return rejected

    async def reject_many(
        self, *, ids: Sequence[UUID]
    ) -> list[TrackLayoutSyncChangeViewDTO]:
        rejected: list[TrackLayoutSyncChangeViewDTO] = []

        for change in await self._changes.get_many(ids=ids):
            rejected.append(
                TrackLayoutSyncChangeViewDTO.model_validate(change)
            )
            await self._changes.delete(change)

        return rejected
