from app.core.exceptions import ConflictError, NotFoundError


class RegistrationClosedError(ConflictError):
    code = "registration_closed"

    def __init__(self) -> None:
        super().__init__("Registration is open only for published tournaments")


class StageStartedError(ConflictError):
    code = "stage_started"

    def __init__(self) -> None:
        super().__init__("The stage has already started")


class RegistrationNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(entity_name="Tournament registration")


class StageConfirmationNotFoundError(NotFoundError):
    def __init__(self) -> None:
        super().__init__(entity_name="Stage confirmation")
