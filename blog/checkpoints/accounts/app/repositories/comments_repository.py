from typing import TYPE_CHECKING
from patera.database.sql import Repository
from app.models import Comment

if TYPE_CHECKING:
    from app import App


class Comments(Repository[Comment, "App"]):
    model = Comment
