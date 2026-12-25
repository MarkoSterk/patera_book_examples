import math
import time
from collections import deque
from typing import Any, Generic, TypeVar

from patera import BaseExtension, Patera

from .config import RateLimitConfig

AppT = TypeVar("AppT", bound=Patera[Any], default=Patera[Any])


class RateLimiter(BaseExtension[AppT, RateLimitConfig], Generic[AppT]):
    """Limits how many requests a client may send in a time window."""

    def init(self) -> None:
        from .middleware import RateLimitMiddleware

        self._hits: dict[str, deque[float]] = {}
        self.app.register_middleware(RateLimitMiddleware)
        self.app.add_on_shutdown_method(self.reset)

    def applies_to(self, path: str) -> bool:
        return self.configs.ENABLED and path.startswith(self.configs.PATH_PREFIX)

    def hit(self, key: str) -> int | None:
        """Records a request. Returns the requests left, or None if refused."""
        now = time.monotonic()
        hits = self._recent(key, now)
        if len(hits) >= self.configs.LIMIT:
            return None
        hits.append(now)
        if len(self._hits) > self.configs.MAX_TRACKED_CLIENTS:
            self._forget_idle(now)
        return self.configs.LIMIT - len(hits)

    def retry_after(self, key: str) -> int:
        """Whole seconds until the client's oldest request leaves the window."""
        now = time.monotonic()
        hits = self._recent(key, now)
        if not hits:
            return 0
        waited = now - hits[0]
        return max(1, math.ceil(self.configs.WINDOW_SECONDS - waited))

    @property
    def tracked_clients(self) -> int:
        return len(self._hits)

    async def reset(self) -> None:
        self._hits.clear()

    def _recent(self, key: str, now: float) -> deque[float]:
        hits = self._hits.setdefault(key, deque())
        while hits and now - hits[0] >= self.configs.WINDOW_SECONDS:
            hits.popleft()
        return hits

    def _forget_idle(self, now: float) -> None:
        for key in list(self._hits):
            if not self._recent(key, now):
                del self._hits[key]
