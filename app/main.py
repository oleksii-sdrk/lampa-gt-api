import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.car_listings.router import car_listing_router
from app.car_sync_changes.router import car_sync_change_router
from app.cars.router import car_router
from app.catalog_sync.router import catalog_sync_router
from app.core.config import settings
from app.core.exceptions import DomainError
from app.core.http_errors import get_status_for
from app.core.routers.dev import dev_router
from app.core.routers.root import root_router
from app.jobs.router import job_router
from app.manufacturer_sync_changes.router import (
    manufacturer_sync_change_router,
)
from app.manufacturers.router import manufacturer_router
from app.sync_changes.router import sync_change_router
from app.tournament_stage_sessions.router import (
    tournament_stage_session_router,
)
from app.tournament_stages.router import tournament_stage_router
from app.tournaments.router import tournament_router
from app.track_layout_sync_changes.router import (
    track_layout_sync_change_router,
)
from app.track_layouts.router import track_layout_router
from app.track_sync.router import track_sync_router
from app.track_sync_changes.router import track_sync_change_router
from app.tracks.router import track_router
from app.user_profiles.router import user_profile_router

logger = logging.getLogger(__name__)

openapi_tags = [
    {"name": "Server"},
    {"name": "User profiles"},
    {"name": "Manufacturers"},
    {"name": "Cars"},
    {"name": "Tracks"},
    {"name": "Track layouts"},
    {"name": "Car listings"},
    {"name": "Catalog sync"},
    {"name": "Manufacturer sync changes"},
    {"name": "Car sync changes"},
    {"name": "Tournaments"},
    {"name": "Tournament stages"},
    {"name": "Tournament stage sessions"},
    {"name": "Jobs"},
]

if settings.debug:
    openapi_tags.append(
        {
            "name": "Dev",
            "description": "Local-dev-only tooling, never mounted in production",
        }
    )


# instantiate the app
app = FastAPI(
    title="Lampa API",
    description="Manage hand-crafted Gran Tourismo 7 custom tournaments",
    version="0.1.0",
    contact={"name": "Oleksii S", "email": "oleksii.fsdev@gmail.com"},
    openapi_tags=openapi_tags,
    root_path=settings.root_path,
)

# wire required middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# wire dev router in debug mode only
if settings.debug:
    app.include_router(dev_router)

# wire routers
app.include_router(root_router)
app.include_router(user_profile_router)
app.include_router(manufacturer_router)
app.include_router(car_router)
app.include_router(track_router)
app.include_router(track_layout_router)
app.include_router(car_listing_router)
app.include_router(catalog_sync_router)
app.include_router(manufacturer_sync_change_router)
app.include_router(car_sync_change_router)
app.include_router(track_sync_router)
app.include_router(track_sync_change_router)
app.include_router(track_layout_sync_change_router)
app.include_router(sync_change_router)
app.include_router(tournament_router)
app.include_router(tournament_stage_router)
app.include_router(tournament_stage_session_router)
app.include_router(job_router)


# exception handlers
@app.exception_handler(DomainError)
async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
    status_code = get_status_for(exc)

    if status_code >= 500:
        logger.error("%s: %s", type(exc).__name__, exc.detail, exc_info=exc)

    body: dict[str, object] = {"detail": exc.detail, "code": exc.code}

    if exc.fields:
        body["fields"] = list(exc.fields)

    return JSONResponse(body, status_code=status_code)
