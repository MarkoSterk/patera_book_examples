from pathlib import Path
from typing import Sequence
from patera import BaseConfig
from patera.logging import DefaultLoggerConfig


class Config(BaseConfig):
    BASE_PATH: str = str(Path(__file__).resolve().parent)
    USE_STATIC_PAGES: bool = True
    STATIC_PAGES_URL: str = "/pages"
    CORS_ALLOW_ORIGINS: Sequence[str] = ["http://localhost:5173"]
    DEFAULT_LOGGER: DefaultLoggerConfig = DefaultLoggerConfig(
        ENQUEUE=False, LEVEL="WARNING",
    )
