from typing import TYPE_CHECKING
from patera.database.sql import Repository
from app.models import Post

if TYPE_CHECKING:
    from app import App


class Posts(Repository[Post, "App"]):
    model = Post
