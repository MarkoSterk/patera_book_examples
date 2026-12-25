from typing import Any
from sqlalchemy import event, update
from sqlalchemy.orm import Session
from app.models.post.post import Post
from app.models.post.revision import Revision


class RevisionListener:
    @staticmethod
    @event.listens_for(Session, "before_flush")
    def advance(session: Session, flush_context: Any, instances: Any) -> None:
        changed = set(session.new) | set(session.dirty) | set(session.deleted)
        if any(isinstance(item, Post) for item in changed):
            session.execute(
                update(Revision).where(Revision.id == 1)
                .values(value=Revision.value + 1)
            )
