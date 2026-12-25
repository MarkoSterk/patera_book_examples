from typing import TYPE_CHECKING
from patera import HttpStatus, Request, Response
from patera.middleware import MiddlewareBase, middleware
from app.exceptions import BlogError
from app.middleware.auth_middleware import BlogAuth

if TYPE_CHECKING:
    from app import App


@middleware(before=BlogAuth)
class SameOriginMiddleware(MiddlewareBase["App"]):
    """
    Rejects state-changing requests that another site sent through the
    visitor's browser. Browsers set Origin and Sec-Fetch-Site themselves;
    a page cannot change them.
    """

    CHANGING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

    async def middleware(self, req: Request) -> Response:
        if req.method in self.CHANGING_METHODS and not self._allowed(req):
            raise BlogError("Request origin is not allowed", HttpStatus.FORBIDDEN)
        return await self.next(req)

    def _allowed(self, req: Request) -> bool:
        origin = req.headers.get("origin")
        fetch_site = req.headers.get("sec-fetch-site")
        if origin is not None and origin != self.app.configs.PUBLIC_ORIGIN.rstrip("/"):
            return False
        # The CSRF token still protects requests from clients that send neither.
        return fetch_site is None or fetch_site == "same-origin"
