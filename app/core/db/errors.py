import logging
from collections.abc import Mapping
from typing import NamedTuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.core.exceptions import (
    ConflictError,
    ConstraintViolationError,
    InvalidReferenceError,
    NotFoundError,
)

logger = logging.getLogger(__name__)


class ConstraintMessage(NamedTuple):
    """What a client sees when a given DB constraint is violated."""

    code: str
    detail: str


def map_db_error(
    err: Exception,
    *,
    entity_name: str,
    messages: Mapping[str, ConstraintMessage],
) -> Exception:
    if isinstance(err, IntegrityError):
        orig = err.orig

        if orig is None:
            return err

        sqlstate = getattr(orig, "sqlstate", None)
        constraint: str | None = getattr(orig.__cause__, "constraint_name", None)
        known = messages.get(constraint) if constraint else None

        if sqlstate in ("23505", "23514") and known is None:
            # Internal names stay out of the response but not out of the logs.
            logger.warning("No message registered for constraint %s", constraint)

        if sqlstate == "23505":
            if known:
                return ConflictError(known.detail, code=known.code)
            return ConflictError(f"{entity_name} already exists", code="already_exists")

        if sqlstate == "23514":
            if known:
                return ConstraintViolationError(known.detail, code=known.code)
            return ConstraintViolationError("Value violates a constraint")

        if sqlstate == "23503":
            return InvalidReferenceError()

        return err

    if isinstance(err, StaleDataError):
        return NotFoundError(entity_name=entity_name)

    return err
