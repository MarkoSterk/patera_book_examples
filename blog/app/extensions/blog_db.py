from typing import TYPE_CHECKING
from patera.database.sql import SqlDatabase
from patera.migrate import Migrate

if TYPE_CHECKING:
    from app import App


class BlogDb(SqlDatabase["App"], Migrate["App"]):
    __db_name__ = "blog"
