import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
logger = logging.getLogger(__name__)


from app.car_listings.router import car_listing_router
from app.cars.router import car_router
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.routers.dev import dev_router
from app.core.routers.root import root_router
from app.jobs.router import job_router
from app.manufacturers.router import manufacturer_router
from app.user_profiles.router import user_profile_router

openapi_tags = [
    {"name": "Server", "description": "Server endpoints"},
    {"name": "User profiles", "description": "User profile endpoints"},
    {"name": "Manufacturers", "description": "Manufacturer endpoints"},
    {"name": "Cars", "description": "Car endpoints"},
    {"name": "Car listings", "description": "Car listing endpoints"},
    {"name": "Jobs", "description": "Cron-triggered sync jobs"},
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
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# wire routers
app.include_router(root_router)
app.include_router(user_profile_router)
app.include_router(manufacturer_router)
app.include_router(car_router)
app.include_router(car_listing_router)
app.include_router(job_router)

if settings.debug:
    app.include_router(dev_router)

# mount static assets
app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")


# exception handlers
@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    # Handled exceptions never reach the server's own error log, so 5xx ones
    # (e.g. an upstream failure during a sync job) would otherwise leave no
    # trace beyond the response body.
    if exc.status_code >= 500:
        logger.error("%s: %s", type(exc).__name__, exc.detail, exc_info=exc)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
