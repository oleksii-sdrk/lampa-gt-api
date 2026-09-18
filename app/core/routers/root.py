from fastapi import APIRouter, Request, status
from fastapi.responses import RedirectResponse

root_router = APIRouter(
    tags=["Server"],
)


@root_router.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/status")


@root_router.get("/status")
def get_status():
    return {"message": "ok"}


@root_router.get("/client", status_code=status.HTTP_200_OK)
def get_client_info(request: Request):
    parsed_headers: dict[str, object] = dict(request.headers.items())
    parsed_cookies: dict[str, str] = dict(request.cookies.items())
    parsed_headers["cookie"] = parsed_cookies

    return {"headers": parsed_headers}
