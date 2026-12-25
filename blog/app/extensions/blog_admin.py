from typing import TYPE_CHECKING
from patera.admin import AdminInterface

if TYPE_CHECKING:
    from app import App


class BlogAdmin(AdminInterface["App"]):
    pass
