from patera import Patera, app

from .config import Config
from .database import Databases


@app(__name__, configs=Config)
class App(Patera[Config]):
    """The notebook application."""

    app_extensions = [Databases]
