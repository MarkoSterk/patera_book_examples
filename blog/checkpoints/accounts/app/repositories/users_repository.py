from typing import TYPE_CHECKING
from patera.database.sql import Repository
from app.models import User

if TYPE_CHECKING:
    from app import App


class Users(Repository[User, "App"]):
    model = User
