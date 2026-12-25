from patera import HttpStatus, MiddlewareBase, Request, Response
from patera.injectable import Inject
from patera.middleware import middleware

from .extension import RateLimiter


@middleware(order=5)
class RateLimitMiddleware(MiddlewareBase):
    """Refuses requests over the limit with 429 Too Many Requests."""

    limiter: Inject[RateLimiter]

    async def middleware(self, req: Request) -> Response:
        if not self.limiter.applies_to(req.path):
            return await self.next(req)

        key = self.client_key(req)
        remaining = self.limiter.hit(key)
        if remaining is None:
            retry_after = self.limiter.retry_after(key)
            return (
                req.res.json({"status": "error", "message": "Too many requests"})
                .status(HttpStatus.TOO_MANY_REQUESTS)
                .set_header("Retry-After", str(retry_after))
            )

        res = await self.next(req)
        res.set_header("X-RateLimit-Remaining", str(remaining))
        return res

    def client_key(self, req: Request) -> str:
        client = req.scope.get("client")
        return client[0] if client else "unknown"
