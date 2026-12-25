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
        if fetch_site is not None and fetch_site != "same-origin":
            return False
        # The blog's own endpoints also check a CSRF token, so other clients
        # may omit both headers there. Admin relies on this check alone.
        proven = origin is not None or fetch_site is not None
        return proven or not self._is_admin(req.path)

    def _is_admin(self, path: str) -> bool:
        configs = self.app.configs
        base = (configs.URL_PREFIX.rstrip("/") + configs.BLOG_ADMIN.ADMIN_BASE_URL).rstrip("/")
        return path == base or path.startswith(base + "/")
