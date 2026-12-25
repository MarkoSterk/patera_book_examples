from datetime import datetime, timezone
from pydantic import field_validator
from app.schemas.input import Input


class PublishInput(Input):
    publish_at: datetime | None = None

    @field_validator("publish_at")
    @classmethod
    def utc_time(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Include a timezone in publish_at")
        return value.astimezone(timezone.utc).replace(tzinfo=None)
