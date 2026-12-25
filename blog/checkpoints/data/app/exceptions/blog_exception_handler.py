from typing import TYPE_CHECKING
from sqlalchemy.exc import IntegrityError
from patera import HttpStatus, Request, Response
from patera.exceptions import ExceptionHandler, exception_handler, handles

if TYPE_CHECKING:
    from app import App


@exception_handler
class BlogErrors(ExceptionHandler["App"]):
    @handles(IntegrityError)
    async def conflict(self, req: Request, exc: IntegrityError) -> Response:
        return req.res.problem("Conflicting data", "A stored value conflicts", HttpStatus.CONFLICT)
