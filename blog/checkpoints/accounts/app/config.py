from pathlib import Path
from typing import Annotated
from pydantic import Field
from patera import BaseConfig
from patera.auth import AuthConfig
from patera.database.sql import SqlDatabaseConfig


class Config(BaseConfig):
    """The values live in .env; see .env.example."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    CORS_ENABLED: bool
    PUBLIC_ORIGIN: str
    COOKIE_SECURE: bool
    SESSION_SECONDS: Annotated[int, Field(ge=60)]

    BLOG_DB: SqlDatabaseConfig
    BLOG_AUTH: AuthConfig
