from patera import Patera, app

from .config import Config


@app(__name__, configs=Config)
class App(Patera[Config]):
    """An application that reads a remote catalogue."""
