from typing import TYPE_CHECKING, cast
from sqlalchemy import select
from patera.injectable import Inject
from patera.taskmanager import TaskManager, schedule_job
from app.extensions.blog_db import BlogDb
from app.models import Outbox, Post
from app.services.mail import Mail
from app.utils import BlogTime

if TYPE_CHECKING:
    from app import App


class Jobs(TaskManager["App"]):
    mail: Inject[Mail]
    job_defaults = {"coalesce": True, "max_instances": 1}

    async def _start_scheduler(self) -> None:
        if self.app.configs.ENABLE_JOBS:
            await super()._start_scheduler()

    @schedule_job("interval", seconds=30, id="publish_due", replace_existing=True)
    async def publish_due(self) -> None:
        database = cast(BlogDb, self.app.extensions["blog"])
        async with database.create_session() as session:
            async with session.begin():
                posts = await Post.query(session).filter(
                    Post.status == "scheduled", Post.publish_at <= BlogTime.utc_now(),
                ).all()
                for post in posts:
                    post.status = "published"

    @schedule_job("interval", seconds=30, id="deliver_mail", replace_existing=True)
    async def deliver_mail(self) -> None:
        if not self.app.configs.MAIL_ENABLED:
            return
        database = cast(BlogDb, self.app.extensions["blog"])
        async with database.create_session() as session:
            messages = list((await session.scalars(
                select(Outbox).where(Outbox.sent_at.is_(None)).order_by(Outbox.id).limit(20)
            )).all())
            for message in messages:
                try:
                    await self.mail.send_email(message.recipient, message.subject, message.body)
                except Exception:
                    self.app.logger.exception("Outbox message {} remains pending", message.id)
                    continue
                message.sent_at = BlogTime.utc_now()
                await session.commit()
