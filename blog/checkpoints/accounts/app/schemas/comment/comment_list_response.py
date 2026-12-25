from pydantic import BaseModel
from app.schemas.comment.comment_response import CommentResponse


class CommentListResponse(BaseModel):
    comments: list[CommentResponse]
