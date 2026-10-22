from collections.abc import Sequence


class DomainError(Exception):
    """Base of every application error. Carries a message and a stable
    machine-readable `code` for clients to localize by. How it maps to an HTTP
    status is decided at the HTTP boundary, not here."""

    code: str = "error"

    def __init__(
        self,
        detail: str,
        *,
        code: str | None = None,
        fields: Sequence[str] = (),
    ) -> None:
        self.detail = detail
        # The request fields the error is about, for a client to point at.
        self.fields = tuple(fields)
        if code is not None:
            self.code = code
        super().__init__(detail)


class NotFoundError(DomainError):
    def __init__(self, entity_name: str) -> None:
        slug = entity_name.strip().lower().replace(" ", "_")
        super().__init__(f"{entity_name} not found", code=f"{slug}_not_found")


class ConflictError(DomainError):
    code = "conflict"


class ConfigurationError(DomainError):
    code = "configuration_error"


class ForbiddenError(DomainError):
    code = "forbidden"

    def __init__(self, detail: str = "Forbidden") -> None:
        super().__init__(detail)


class UnauthenticatedError(DomainError):
    code = "unauthenticated"

    def __init__(self, detail: str = "Not authenticated") -> None:
        super().__init__(detail)


class ConstraintViolationError(DomainError):
    code = "constraint_violation"


class InvalidReferenceError(DomainError):
    code = "invalid_reference"

    def __init__(self) -> None:
        super().__init__("Referenced record does not exist")


class UpstreamError(DomainError):
    """The external source (GT7 site / listings feed) was unreachable or
    returned something we can't use: not a client mistake and not a bug in
    this app."""

    code = "upstream_error"
