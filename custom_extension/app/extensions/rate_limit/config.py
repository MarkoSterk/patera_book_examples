from pydantic import BaseModel, Field


class RateLimitConfig(BaseModel):
    """Settings for the RateLimiter extension."""

    ENABLED: bool = True
    LIMIT: int = Field(60, ge=1)
    WINDOW_SECONDS: float = Field(60, gt=0)
    PATH_PREFIX: str = "/api"
    MAX_TRACKED_CLIENTS: int = Field(10_000, ge=1)
