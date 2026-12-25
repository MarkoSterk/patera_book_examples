from pydantic import BaseModel
from app.schemas.utc_datetime import UtcDatetime


class CommentResponse(BaseModel):
    id: int
    post_id: int
    author_id: int
    author: str
    body: str
    created_at: UtcDatetime
