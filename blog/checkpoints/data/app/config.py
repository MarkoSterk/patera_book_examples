from pathlib import Path
from patera import BaseConfig
from patera.database.sql import SqlDatabaseConfig


class Config(BaseConfig):
    """The values live in .env; see .env.example."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    CORS_ENABLED: bool

    BLOG_DB: SqlDatabaseConfig
