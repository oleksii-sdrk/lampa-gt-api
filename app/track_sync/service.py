import asyncio
from collections import Counter
from collections.abc import Mapping

import httpx

from app.core.exceptions import UpstreamError
from app.gt7_tracklist.fetch import fetch_track_logo_url, fetch_tracklist
from app.gt7_tracklist.mapping import map_track_layouts, map_tracks
from app.track_layout_sync_changes.enums import TrackLayoutSyncChangeKind
from app.track_sync.planning import (
    plan_track_changes,
    plan_track_layout_changes,
)
from app.track_sync.repository import TrackSyncRepository
from app.track_sync.schemas import TrackSyncChangePlan, TrackSyncStatsDTO


async def _with_logo(
    client: httpx.AsyncClient,
    plan: TrackSyncChangePlan,
    logo_chunk_urls: Mapping[str, str],
) -> TrackSyncChangePlan:
    """A new track without a logo is staged all the same: one can be
    uploaded once it is approved."""
    chunk_url = logo_chunk_urls.get(plan.snapshot.external_id)

    if chunk_url is None:
        return plan

    try:
        logo_url = await fetch_track_logo_url(client, chunk_url)
    except UpstreamError:
        return plan

    return plan.model_copy(update={"logo_url": logo_url})


class TrackSyncService:
    """Compares the GT7 track list with the stored tracks and layouts and
    leaves every difference for the admin to approve or reject. It never
    writes to `tracks` or `track_layouts` itself."""

    def __init__(self, repo: TrackSyncRepository):
        self._repo = repo

    async def run(self) -> TrackSyncStatsDTO:
        # Everything that can fail on GT7's side fails before any write.
        async with httpx.AsyncClient() as client:
            tracklist = await fetch_tracklist(client)
            track_plans = plan_track_changes(
                map_tracks(tracklist), await self._repo.get_tracks()
            )
            track_plans = list(
                await asyncio.gather(
                    *(
                        _with_logo(client, plan, tracklist.logo_chunk_urls)
                        for plan in track_plans
                    )
                )
            )

        layout_plans = plan_track_layout_changes(
            map_track_layouts(tracklist), await self._repo.get_track_layouts()
        )

        await self._repo.replace_changes(
            tracks=track_plans, layouts=layout_plans
        )

        layout_counts = Counter(plan.kind for plan in layout_plans)

        return TrackSyncStatsDTO(
            tracks=len(track_plans),
            layouts={
                kind: layout_counts[kind] for kind in TrackLayoutSyncChangeKind
            },
        )
