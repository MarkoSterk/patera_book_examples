from patera import Patera, app
from .config import Config
from .extensions import Databases


@app(__name__, configs=Config)
class App(Patera[Config]):
    app_extensions = [Databases]
