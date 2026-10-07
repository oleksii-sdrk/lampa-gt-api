from app.core.exceptions import (
    ConfigurationError,
    ConflictError,
    ConstraintViolationError,
    DomainError,
    ForbiddenError,
    InvalidReferenceError,
    NotFoundError,
    UnauthenticatedError,
    UpstreamError,
)

STATUS_BY_ERROR: dict[type[DomainError], int] = {
    UnauthenticatedError: 401,
    ForbiddenError: 403,
    NotFoundError: 404,
    ConflictError: 409,
    ConstraintViolationError: 422,
    InvalidReferenceError: 422,
    ConfigurationError: 500,
    UpstreamError: 502,
}


def get_status_for(exc: DomainError) -> int:
    return next(
        (
            code
            for cls, code in STATUS_BY_ERROR.items()
            if isinstance(exc, cls)
        ),
        500,
    )
