import asyncio
from typing import Any

import httpx
from pydantic import TypeAdapter, ValidationError

from app.jobs.exceptions import UpstreamError
from app.jobs.sync.catalog.config import GT7_BASE_URL
from app.jobs.sync.catalog.js_literal import (
    JSLiteralParseError,
    parse_js_module_literal,
)
from app.jobs.sync.catalog.schemas import (
    RawCarDTO,
    RawCountryDTO,
    RawDescriptionDTO,
    RawTrackMetricDTO,
    RawTrackNamesDTO,
    RawTunerDTO,
)
from app.jobs.upstream import get_upstream, summarize_validation_error

_raw_cars_by_id = TypeAdapter(dict[str, RawCarDTO])
_raw_tuners_by_id = TypeAdapter(dict[str, RawTunerDTO])
_raw_descriptions_by_id = TypeAdapter(dict[str, RawDescriptionDTO])
_raw_countries_by_id = TypeAdapter(dict[str, RawCountryDTO])
_raw_track_metrics_by_id = TypeAdapter(dict[str, RawTrackMetricDTO])
_raw_track_names_by_id = TypeAdapter(dict[str, RawTrackNamesDTO])
_string_list = TypeAdapter(list[str])
_string = TypeAdapter(str)


async def _fetch_chunk[T](
    url: str, adapter: TypeAdapter[T], *, client: httpx.AsyncClient
) -> T:
    response = await get_upstream(client, url, what="GT7 catalog chunk")

    try:
        # json5 is pure Python and takes ~1-2s on the large chunks; keep it
        # off the event loop.
        literal: Any = await asyncio.to_thread(parse_js_module_literal, response.text)
    except JSLiteralParseError as err:
        raise UpstreamError(f"Could not parse GT7 catalog chunk {url}: {err}") from err

    try:
        return adapter.validate_python(literal)
    except ValidationError as err:
        raise UpstreamError(
            f"GT7 catalog chunk {url} has an unexpected shape: "
            f"{summarize_validation_error(err)}"
        ) from err


async def fetch_car_id_list(url: str, *, client: httpx.AsyncClient) -> list[str]:
    return await _fetch_chunk(url, _string_list, client=client)


async def fetch_cars(url: str, *, client: httpx.AsyncClient) -> dict[str, RawCarDTO]:
    return await _fetch_chunk(url, _raw_cars_by_id, client=client)


async def fetch_tuners(
    url: str, *, client: httpx.AsyncClient
) -> dict[str, RawTunerDTO]:
    return await _fetch_chunk(url, _raw_tuners_by_id, client=client)


async def fetch_descriptions(
    url: str, *, client: httpx.AsyncClient
) -> dict[str, RawDescriptionDTO]:
    return await _fetch_chunk(url, _raw_descriptions_by_id, client=client)


async def fetch_countries(
    url: str, *, client: httpx.AsyncClient
) -> dict[str, RawCountryDTO]:
    return await _fetch_chunk(url, _raw_countries_by_id, client=client)


async def fetch_country_id_list(url: str, *, client: httpx.AsyncClient) -> list[str]:
    return await _fetch_chunk(url, _string_list, client=client)


async def fetch_track_id_list(url: str, *, client: httpx.AsyncClient) -> list[str]:
    return await _fetch_chunk(url, _string_list, client=client)


async def fetch_track_metrics(
    url: str, *, client: httpx.AsyncClient
) -> dict[str, RawTrackMetricDTO]:
    return await _fetch_chunk(url, _raw_track_metrics_by_id, client=client)


async def fetch_track_names(
    url: str, *, client: httpx.AsyncClient
) -> dict[str, RawTrackNamesDTO]:
    return await _fetch_chunk(url, _raw_track_names_by_id, client=client)


async def fetch_track_thumbnail_url(url: str, *, client: httpx.AsyncClient) -> str:
    # The chunk is `const t="/common/dist/gt7/tracklist/assets/<id>-<hash>.png";
    # export{t as default};` -- a site-relative path.
    path = await _fetch_chunk(url, _string, client=client)

    if not path.startswith("/") or not path.endswith(".png"):
        raise UpstreamError(f"GT7 track thumbnail chunk {url} has an unexpected path")

    return f"{GT7_BASE_URL}{path}"
