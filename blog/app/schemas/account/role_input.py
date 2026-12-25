from typing import Literal
from app.schemas.input import Input


class RoleInput(Input):
    role: Literal["reader", "author", "editor", "admin"]
