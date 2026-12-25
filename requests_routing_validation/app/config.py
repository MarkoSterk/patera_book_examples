from pathlib import Path

from pydantic import BaseModel, Field
from patera import BaseConfig


class GreetingSettings(BaseModel):
    PREFIX: str = Field("Hello", min_length=1)


class Config(BaseConfig):
    BASE_PATH: str = str(Path(__file__).resolve().parent)
    APP_NAME: str = "Patera Construction Example"
    VERSION: str = "1.0.0"
    URL_PREFIX: str = "/demo"
    GREETING_SERVICE: GreetingSettings = Field(
        default_factory=GreetingSettings
    )
