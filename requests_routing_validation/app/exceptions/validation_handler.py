from patera import HttpStatus, Request, Response
from patera.exceptions import (
    ExceptionHandler, RequestValidationError, exception_handler,
    handles,
)
from app import App
from app.schemas.greetings import ValidationProblem


@exception_handler
class ValidationHandler(ExceptionHandler[App]):
    @handles(RequestValidationError)
    async def invalid_input(
        self, req: Request, exc: RequestValidationError
    ) -> Response[ValidationProblem]:
        return req.res.json({"detail": exc.errors}).status(
            HttpStatus.UNPROCESSABLE_ENTITY
        )
