from pydantic import BaseModel, ConfigDict
from app.schemas.post.post_response import PostResponse


class PostListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    posts: list[PostResponse]
