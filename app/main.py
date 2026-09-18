from pathlib import Path

import jwt
from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

ASSETS_DIR = Path(__file__).resolve().parent / "assets"


from app.auth.router import auth_router
from app.core.exceptions import AppError
from app.core.routers.root import root_router
from app.security.csrf import ensure_csrf_cookie
from app.users.router import users_router

openapi_tags = [
    {"name": "Server", "description": "Server endpoints"},
    {"name": "Users", "description": "Users endpoints"},
    {"name": "Auth", "description": "Auth endpoints"},
]


# instantiate the app
app = FastAPI(
    title="Lampa API",
    description="Manage hand-crafted Gran Tourismo 7 custom tournaments",
    version="0.1.0",
    contact={"name": "Oleksii S", "email": "oleksii.fsdev@gmail.com"},
    openapi_tags=openapi_tags,
    dependencies=[Depends(ensure_csrf_cookie)],
)

# wire required middlewares
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# wire routers
app.include_router(root_router)
app.include_router(auth_router)
app.include_router(users_router)

# mount static assets
app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")


# exception handlers
@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(jwt.InvalidTokenError)
async def invalid_token_handler(_: Request, __: jwt.InvalidTokenError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": "Not authenticated"},
    )
