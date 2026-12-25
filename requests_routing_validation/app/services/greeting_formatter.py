from typing import TYPE_CHECKING

from patera import Service

if TYPE_CHECKING:
    from app import App


class GreetingFormatter(Service["App"]):
    """Format a greeting without retaining request data."""

    def format(self, prefix: str, name: str) -> str:
        return f"{prefix}, {name}!"
