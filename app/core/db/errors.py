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
    # The request fields that caused the violation.
    fields: tuple[str, ...] = ()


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
        constraint: str | None = getattr(
            orig.__cause__, "constraint_name", None
        )
        known = messages.get(constraint) if constraint else None

        if sqlstate in ("23505", "23514") and known is None:
            # Internal names stay out of the response but not out of the logs.
            logger.warning(
                "No message registered for constraint %s", constraint
            )

        if sqlstate == "23505":
            if known:
                return ConflictError(
                    detail=known.detail,
                    code=known.code,
                    fields=known.fields,
                )
            return ConflictError(
                detail=f"{entity_name} already exists",
                code="already_exists",
            )

        if sqlstate == "23514":
            if known:
                return ConstraintViolationError(
                    detail=known.detail,
                    code=known.code,
                    fields=known.fields,
                )
            return ConstraintViolationError(
                detail="Value violates a constraint",
            )

        if sqlstate == "23502":
            column = getattr(orig.__cause__, "column_name", None)
            detail = (
                f"{column} is required"
                if column
                else "A required value is missing"
            )
            return ConstraintViolationError(
                detail=detail,
                code="field_required",
            )

        if sqlstate == "23503":
            # The statement, unlike the server message, does not depend on the
            # server locale: a DELETE hit a reference, a write points nowhere.
            if (err.statement or "").lstrip().upper().startswith("DELETE"):
                return ConflictError(
                    detail="Record is still referenced by other records",
                    code="still_referenced",
                )
            if known:
                return ConflictError(
                    detail=known.detail,
                    code=known.code,
                    fields=known.fields,
                )
            return InvalidReferenceError()

        return err

    if isinstance(err, StaleDataError):
        return NotFoundError(entity_name=entity_name)

    return err
