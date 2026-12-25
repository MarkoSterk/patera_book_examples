from app.schemas.post.post_input import PostInput
from app.schemas.post.publish_input import PublishInput


class PostCreateInput(PostInput, PublishInput):
    """Post contents and an optional, timezone-aware publication date."""
