from typing import TYPE_CHECKING
from sqlalchemy.exc import IntegrityError
from patera import HttpStatus, Request, Response
from patera.auth import AuthenticationException, AuthorizationException
from patera.exceptions import (
    ExceptionHandler, RequestValidationError, exception_handler, handles,
)
from app.exceptions.blog_error import BlogError

if TYPE_CHECKING:
    from app import App


@exception_handler
class BlogErrors(ExceptionHandler["App"]):
    @handles(BlogError)
    async def domain(self, req: Request, exc: BlogError) -> Response:
        return req.res.problem("Request failed", str(exc), exc.status)

    @handles(RequestValidationError)
    async def validation(self, req: Request, exc: RequestValidationError) -> Response:
        return req.res.problem(
            "Invalid input", "Check the submitted fields",
            HttpStatus.UNPROCESSABLE_ENTITY, extra={"errors": exc.errors},
        )

    @handles(AuthenticationException)
    async def authentication(self, req: Request, exc: AuthenticationException) -> Response:
        return req.res.problem("Login required", "Sign in to continue", HttpStatus.UNAUTHORIZED)

    @handles(AuthorizationException)
    async def authorization(self, req: Request, exc: AuthorizationException) -> Response:
        return req.res.problem(
            "Permission required", "Your account cannot perform this action",
            HttpStatus.FORBIDDEN,
        )

    @handles(IntegrityError)
    async def conflict(self, req: Request, exc: IntegrityError) -> Response:
        return req.res.problem(
            "Conflicting data", "A unique value or related record conflicts",
            HttpStatus.CONFLICT,
        )
