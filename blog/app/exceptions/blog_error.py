from patera import HttpStatus


class BlogError(Exception):
    def __init__(self, message: str, status: HttpStatus = HttpStatus.BAD_REQUEST) -> None:
        super().__init__(message)
        self.status = status
