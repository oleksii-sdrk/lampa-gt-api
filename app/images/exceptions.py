from app.core.exceptions import ConstraintViolationError


class ImageTypeUnsupportedError(ConstraintViolationError):
    code = "image_type_unsupported"

    def __init__(self) -> None:
        super().__init__(
            "The image must be a PNG, a JPEG or a WebP", fields=("file",)
        )


class ImageTooLargeError(ConstraintViolationError):
    code = "image_too_large"

    def __init__(self, limit_mb: int) -> None:
        super().__init__(
            f"The image must not be larger than {limit_mb} MB",
            fields=("file",),
        )
