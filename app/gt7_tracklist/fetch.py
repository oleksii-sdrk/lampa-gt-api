import asyncio
import re

import httpx
from pydantic import TypeAdapter

from app.core.exceptions import UpstreamError
from app.gt7_catalog.config import GT7_BASE_URL
from app.gt7_catalog.fetch import fetch_chunk, fetch_index_js
from app.gt7_tracklist.config import (
    GT7_TRACKLIST_ASSETS_URL,
    GT7_TRACKLIST_METRIC_LOCALE,
    GT7_TRACKLIST_NAMES_LOCALE,
    GT7_TRACKLIST_PAGE_URL,
)
from app.gt7_tracklist.schemas import RawTrackLayoutDTO, RawTracklistDTO

# `".../track_logos/light/30cb0b.png":()=>B(()=>import(`./30cb0b-B4Ozt.js`)`:
# the chunk exports the logo's path, whose hash changes with every build.
_LOGO_CHUNK_RE = re.compile(
    r"track_logos/light/([0-9a-f]{6})\.png\W+\(\)=>\w+\(\(\)=>import\("
    r"[`\"']\./([\w-]+\.js)[`\"']"
)

_layouts_adapter = TypeAdapter(dict[str, RawTrackLayoutDTO])
_logo_adapter = TypeAdapter(str)


def resolve_tracks_chunk_url(index_js: str, locale: str) -> str:
    """The URL of the `tracks.<locale>-<hash>.js` chunk the bundle names."""
    pattern = re.compile(rf"\b(tracks\.{re.escape(locale)}-[\w-]+\.js)")
    match = pattern.search(index_js)

    if match is None:
        raise UpstreamError(
            f"Could not find the tracks.{locale} chunk "
            "in the GT7 tracklist index bundle"
        )

    return f"{GT7_TRACKLIST_ASSETS_URL}/{match.group(1)}"


def find_logo_chunk_urls(index_js: str) -> dict[str, str]:
    return {
        track_id: f"{GT7_TRACKLIST_ASSETS_URL}/{chunk}"
        for track_id, chunk in _LOGO_CHUNK_RE.findall(index_js)
    }


async def fetch_tracklist(client: httpx.AsyncClient) -> RawTracklistDTO:
    """Every layout of the GT7 track list, in metres and in English."""
    index_js = await fetch_index_js(
        client, GT7_TRACKLIST_PAGE_URL, what="GT7 track list page"
    )
    metric, english = await asyncio.gather(
        *(
            fetch_chunk(
                resolve_tracks_chunk_url(index_js, locale),
                _layouts_adapter,
                client=client,
            )
            for locale in (
                GT7_TRACKLIST_METRIC_LOCALE,
                GT7_TRACKLIST_NAMES_LOCALE,
            )
        )
    )
    return RawTracklistDTO(
        metric=metric,
        english=english,
        logo_chunk_urls=find_logo_chunk_urls(index_js),
    )


async def fetch_track_logo_url(
    client: httpx.AsyncClient, logo_chunk_url: str
) -> str:
    path = await fetch_chunk(logo_chunk_url, _logo_adapter, client=client)
    return f"{GT7_BASE_URL}{path}"
