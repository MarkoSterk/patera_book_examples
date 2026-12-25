from pathlib import Path
from typing import Annotated
from pydantic import Field
from patera import BaseConfig
from patera.admin import AdminConfig
from patera.auth import AuthConfig
from patera.caching import CachingConfig
from patera.database.sql import SqlDatabaseConfig
from patera.email import EmailConfig
from patera.taskmanager import TaskManagerConfig


class Config(BaseConfig):
    """The values live in .env; see .env.example."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    CORS_ENABLED: bool
    PUBLIC_ORIGIN: str
    COOKIE_SECURE: bool
    SESSION_SECONDS: Annotated[int, Field(ge=60)]
    ENABLE_JOBS: bool
    MAIL_ENABLED: bool

    BLOG_DB: SqlDatabaseConfig
    BLOG_AUTH: AuthConfig
    PUBLIC_CACHE: CachingConfig
    MAIL: EmailConfig
    JOBS: TaskManagerConfig
    BLOG_ADMIN: AdminConfig
