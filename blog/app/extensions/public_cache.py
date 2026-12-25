from typing import TYPE_CHECKING
from patera.caching import Caching

if TYPE_CHECKING:
    from app import App  # noqa: F401


class PublicCache(Caching["App"]):
    """Uses the default in-memory backend, configured from PUBLIC_CACHE."""
