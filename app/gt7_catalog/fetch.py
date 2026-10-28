import asyncio
import re
from typing import Any
from urllib.parse import urljoin

import httpx
from pydantic import TypeAdapter, ValidationError

from app.core.exceptions import UpstreamError
from app.gt7_catalog.config import (
    GT7_BASE_URL,
    GT7_CARLIST_ASSETS_URL,
    GT7_CARLIST_PAGE_URL,
    GT7_CATALOG_LOCALE,
)
from app.gt7_catalog.literal import JSLiteralError, parse_js_module_literal
from app.gt7_catalog.schemas import RawCarDTO, RawCatalogDTO, RawTunerDTO
from app.jobs.upstream import get_upstream, summarize_validation_error

_INDEX_SCRIPT_RE = re.compile(
    r'<script[^>]*type="module"[^>]*src="([^"]*index-[^"]+\.js)"'
)

_cars_adapter = TypeAdapter(dict[str, RawCarDTO])
_tuners_adapter = TypeAdapter(dict[str, RawTunerDTO])


def resolve_chunk_url(index_js: str, name: str) -> str:
    """The URL of a catalog chunk (e.g. `cars.ru-<hash>.js`) as the index
    bundle names it; the hash changes whenever the data does."""
    pattern = re.compile(
        rf"\b({re.escape(name)}\.{re.escape(GT7_CATALOG_LOCALE)}-[\w-]+\.js)"
    )
    match = pattern.search(index_js)

    if match is None:
        raise UpstreamError(
            f"Could not find the {name}.{GT7_CATALOG_LOCALE} chunk "
            "in the GT7 index bundle"
        )

    return f"{GT7_CARLIST_ASSETS_URL}/{match.group(1)}"


async def fetch_index_js(
    client: httpx.AsyncClient, page_url: str, *, what: str
) -> str:
    """The index bundle a GT7 list page loads: it names the page's chunks."""
    page = await get_upstream(client, page_url, what=what)
    match = _INDEX_SCRIPT_RE.search(page.text)

    if match is None:
        raise UpstreamError("Could not find the GT7 index bundle on the page")

    index = await get_upstream(
        client, urljoin(GT7_BASE_URL, match.group(1)), what="GT7 index bundle"
    )
    return index.text


async def fetch_chunk[T](
    url: str, adapter: TypeAdapter[T], *, client: httpx.AsyncClient
) -> T:
    response = await get_upstream(client, url, what="GT7 catalog chunk")

    try:
        literal: Any = parse_js_module_literal(response.text)
    except JSLiteralError as err:
        raise UpstreamError(
            f"Could not parse GT7 catalog chunk {url}: {err}"
        ) from err

    try:
        return adapter.validate_python(literal)
    except ValidationError as err:
        raise UpstreamError(
            f"GT7 catalog chunk {url} has an unexpected shape: "
            f"{summarize_validation_error(err)}"
        ) from err


async def fetch_catalog(client: httpx.AsyncClient) -> RawCatalogDTO:
    """Every car and every manufacturer (tuner) of the GT7 car list."""
    index_js = await fetch_index_js(
        client, GT7_CARLIST_PAGE_URL, what="GT7 car list page"
    )
    cars, tuners = await asyncio.gather(
        fetch_chunk(
            resolve_chunk_url(index_js, "cars"), _cars_adapter, client=client
        ),
        fetch_chunk(
            resolve_chunk_url(index_js, "tuners"),
            _tuners_adapter,
            client=client,
        ),
    )
    return RawCatalogDTO(cars=cars, tuners=tuners)
