from app.core.exceptions import ConflictError, NotFoundError


class TournamentNotFoundError(NotFoundError):
    def __init__(self):
        super().__init__(entity_name="Tournament")


class TournamentNotPublishableError(ConflictError):
    code = "not_publishable"

    def __init__(self) -> None:
        super().__init__(
            "A tournament needs a stage with at least one race to be published",
            fields=["status"],
        )
