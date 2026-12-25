from pydantic import BaseModel, ConfigDict
from app.schemas.utc_datetime import UtcDatetime


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    body: str
    tags: str
    status: str
    author_id: int
    publish_at: UtcDatetime | None
