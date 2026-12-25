from typing import TYPE_CHECKING
from patera.database.sql import SqlDatabaseManager
from app.extensions.blog_db import BlogDb

if TYPE_CHECKING:
    from app import App


class Databases(SqlDatabaseManager["App"]):
    databases = [BlogDb]
