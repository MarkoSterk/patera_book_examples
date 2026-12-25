from pydantic import Field
from app.schemas.input import Input


class CommentInput(Input):
    body: str = Field(min_length=1, max_length=2000)
