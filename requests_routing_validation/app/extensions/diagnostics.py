from typing import TYPE_CHECKING

from patera import BaseExtension

if TYPE_CHECKING:
    from app import App


class Diagnostics(BaseExtension["App"]):
    """Contribute an application-level startup action."""

    def init(self) -> None:
        self.app.add_on_startup_method(self.report_ready)

    async def report_ready(self) -> None:
        self.app.logger.info("Diagnostics startup action ran")
