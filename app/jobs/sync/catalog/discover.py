import re
from dataclasses import dataclass
from urllib.parse import urljoin

import httpx

from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.config import (
    GT7_ASSETS_BASE_URL,
    GT7_BASE_URL,
    GT7_TRACKLIST_ASSETS_BASE_URL,
    GT7_TRACKS_METRIC_LOCALE,
    GT7_TRACKS_TEXT_LOCALE,
)
from app.jobs.upstream import get_upstream

_SPECIAL_RE_CHARS = re.compile(r"[.*+?^${}()|\[\]\\]")
_SCRIPT_SRC_RE = re.compile(
    r'<script[^>]*type="module"[^>]*src="([^"]*index-[^"]+\.js)"'
)
# `"…/track_logos/light/<baseId>.png":()=>se(()=>import("./<baseId>-<hash>.js"),[])`
_TRACK_THUMBNAIL_CHUNK_RE = re.compile(
    r'track_logos/light/([0-9a-f]+)\.png"\s*:\s*\(\)\s*=>\s*[\w$]+\(\s*\(\)\s*=>\s*'
    r'import\("\./([\w-]+\.js)"\)'
)


@dataclass(frozen=True)
class ChunkUrls:
    car_id_list_url: str
    cars_url: str
    tuners_url: str
    descriptions_url: str
    countries_url: str
    country_id_list_url: str


@dataclass(frozen=True)
class TrackChunkUrls:
    tracks_metric_url: str
    tracks_names_url: str
    track_id_list_url: str
    # baseId -> URL of the tiny chunk exporting that track's thumbnail path
    thumbnail_chunk_urls: dict[str, str]


def _escape_regex(value: str) -> str:
    return _SPECIAL_RE_CHARS.sub(lambda m: "\\" + m.group(0), value)


def _must_match(pattern: re.Pattern[str], text: str, label: str) -> str:
    match = pattern.search(text)
    if not match or not match.group(1):
        raise UpstreamError(f"Could not resolve {label} in the GT7 site bundle")
    return match.group(1)


def _resolve_chunk_name(index_js: str, locale: str, base_name: str) -> str:
    escaped_locale = _escape_regex(locale)
    escaped_base = _escape_regex(base_name)
    pattern = re.compile(rf"({escaped_base}\.{escaped_locale}-[A-Za-z0-9_-]+\.js)")
    return _must_match(pattern, index_js, f"{base_name}.{locale} chunk")


async def _fetch_index_js(
    section: str, locale: str, *, client: httpx.AsyncClient
) -> str:
    # The trailing slash matters: /gt7/tracklist answers 302 (to a jsessionid
    # URL), /gt7/tracklist/ answers 200.
    list_page_url = f"{GT7_BASE_URL}/{locale}/gt7/{section}/"
    html_response = await get_upstream(client, list_page_url, what="GT7 list page")

    script_src = _must_match(_SCRIPT_SRC_RE, html_response.text, "index bundle src")
    index_url = urljoin(GT7_BASE_URL, script_src)

    index_response = await get_upstream(client, index_url, what="GT7 index bundle")
    return index_response.text


async def discover_chunk_urls(locale: str, *, client: httpx.AsyncClient) -> ChunkUrls:
    index_js = await _fetch_index_js("carlist", locale, client=client)

    return ChunkUrls(
        car_id_list_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'cars-id-list')}",
        cars_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'cars')}",
        tuners_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'tuners')}",
        descriptions_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'descriptions')}",
        countries_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'countries')}",
        country_id_list_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'countries-id-list')}",
    )


async def discover_track_chunk_urls(*, client: httpx.AsyncClient) -> TrackChunkUrls:
    # One index bundle lists the chunks of every locale, so a single page load
    # resolves both the metric (de) and the text (gb) chunks.
    index_js = await _fetch_index_js("tracklist", GT7_TRACKS_TEXT_LOCALE, client=client)

    thumbnail_chunk_urls = {
        base_id: f"{GT7_TRACKLIST_ASSETS_BASE_URL}/{chunk_name}"
        for base_id, chunk_name in _TRACK_THUMBNAIL_CHUNK_RE.findall(index_js)
    }
    if not thumbnail_chunk_urls:
        raise UpstreamError(
            "Could not resolve track thumbnail chunks in the GT7 site bundle"
        )

    return TrackChunkUrls(
        tracks_metric_url=f"{GT7_TRACKLIST_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, GT7_TRACKS_METRIC_LOCALE, 'tracks')}",
        tracks_names_url=f"{GT7_TRACKLIST_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, GT7_TRACKS_TEXT_LOCALE, 'tracks')}",
        track_id_list_url=f"{GT7_TRACKLIST_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, GT7_TRACKS_TEXT_LOCALE, 'tracks-id-list')}",
        thumbnail_chunk_urls=thumbnail_chunk_urls,
    )
