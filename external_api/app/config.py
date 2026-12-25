from pathlib import Path

from patera import BaseConfig


class Config(BaseConfig):
    """Settings for the external API example."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
    CATALOGUE_URL: str
