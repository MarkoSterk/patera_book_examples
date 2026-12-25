from typing import TYPE_CHECKING

from patera import Service
from patera.injectable import Inject

from app.config import GreetingSettings
from .greeting_formatter import GreetingFormatter

if TYPE_CHECKING:
    from app import App


class GreetingService(Service["App", GreetingSettings]):
    formatter: Inject[GreetingFormatter]

    def init(self) -> None:
        self.started = False

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.started = False

    def greet(self, name: str) -> str:
        return self.formatter.format(self.configs.PREFIX, name)
