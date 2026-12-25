from patera import Patera, app

from .config import Config


@app(__name__, configs=Config)
class App(Patera[Config]):
    """The greeting application."""
