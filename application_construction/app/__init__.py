from patera import Patera, app, on_shutdown, on_startup
from patera.injectable import Inject

from .config import Config
from .extensions.diagnostics import Diagnostics
from .services.greeting_service import GreetingService


@app(__name__, configs=Config)
class App(Patera[Config]):
    app_extensions = [Diagnostics]
    greetings: Inject[GreetingService]

    @on_startup
    async def startup(self) -> None:
        await self.greetings.start()
        self.logger.info("Greeting service started")

    @on_shutdown
    async def shutdown(self) -> None:
        await self.greetings.stop()
        self.logger.info("Greeting service stopped")
