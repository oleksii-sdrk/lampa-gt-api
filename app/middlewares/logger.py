import json
import logging
import sys
import time

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("lampa.http")

if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(
        logging.Formatter(
            "%(asctime)s  %(levelname)s  %(message)s", "%H:%M:%S"
        )
    )
    logger.addHandler(_handler)
logger.setLevel(logging.INFO)
logger.propagate = False


class HttpLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.monotonic()

        response = await call_next(request)

        elapsed = (time.monotonic() - start) * 1000

        logger.info(
            "%s %s %d %.1fms\n%s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed,
            json.dumps(dict(request.headers), indent=2),
        )

        return response
