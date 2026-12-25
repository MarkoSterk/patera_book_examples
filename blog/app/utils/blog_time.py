from datetime import datetime, timezone
from typing import Any


class BlogTime:
    """SQLite DATETIME values are stored as naive UTC; normalize at boundaries."""

    @staticmethod
    def utc_now() -> datetime:
        return datetime.now(timezone.utc).replace(tzinfo=None)

    @staticmethod
    def as_utc(value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value

    @staticmethod
    def publication_values(publish_at: datetime | None = None) -> dict[str, Any]:
        now = BlogTime.utc_now()
        publish_at = publish_at or now
        return {"publish_at": publish_at,
                "status": "scheduled" if publish_at > now else "published"}
