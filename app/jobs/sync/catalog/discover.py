import re
from dataclasses import dataclass
from urllib.parse import urljoin

import httpx

from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.config import GT7_ASSETS_BASE_URL, GT7_BASE_URL
from app.jobs.upstream import get_upstream

_SPECIAL_RE_CHARS = re.compile(r"[.*+?^${}()|\[\]\\]")
_SCRIPT_SRC_RE = re.compile(
    r'<script[^>]*type="module"[^>]*src="([^"]*index-[^"]+\.js)"'
)


@dataclass(frozen=True)
class ChunkUrls:
    car_id_list_url: str
    cars_url: str
    tuners_url: str
    descriptions_url: str
    countries_url: str
    country_id_list_url: str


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


async def discover_chunk_urls(locale: str, *, client: httpx.AsyncClient) -> ChunkUrls:
    list_page_url = f"{GT7_BASE_URL}/{locale}/gt7/carlist"
    html_response = await get_upstream(client, list_page_url, what="GT7 list page")

    script_src = _must_match(_SCRIPT_SRC_RE, html_response.text, "index bundle src")
    index_url = urljoin(GT7_BASE_URL, script_src)

    index_response = await get_upstream(client, index_url, what="GT7 index bundle")
    index_js = index_response.text

    return ChunkUrls(
        car_id_list_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'cars-id-list')}",
        cars_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'cars')}",
        tuners_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'tuners')}",
        descriptions_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'descriptions')}",
        countries_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'countries')}",
        country_id_list_url=f"{GT7_ASSETS_BASE_URL}/{_resolve_chunk_name(index_js, locale, 'countries-id-list')}",
    )
