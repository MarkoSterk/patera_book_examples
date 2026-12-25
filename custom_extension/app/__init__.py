from patera import Patera, app

from .config import Config
from .extensions.rate_limit import RateLimiter


@app(__name__, configs=Config)
class App(Patera[Config]):
    """An application protected by our own extension."""

    app_extensions = [RateLimiter]
