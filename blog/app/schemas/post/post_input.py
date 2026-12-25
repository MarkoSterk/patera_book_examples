from pydantic import Field
from app.schemas.input import Input


class PostInput(Input):
    title: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=100, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    body: str = Field(min_length=1, max_length=50000)
    tags: str = Field(default="", max_length=200)
