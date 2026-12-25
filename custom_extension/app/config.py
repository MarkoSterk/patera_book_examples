from pathlib import Path

from patera import BaseConfig

from .extensions.rate_limit import RateLimitConfig


class Config(BaseConfig):
    """Settings for the rate limit example."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    RATE_LIMITER: RateLimitConfig = RateLimitConfig(LIMIT=5)
