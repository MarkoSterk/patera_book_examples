from pathlib import Path

from patera import BaseConfig


class Config(BaseConfig):
    """Settings for the greeting application."""

    BASE_PATH: str = str(Path(__file__).resolve().parent)
