from typing import TYPE_CHECKING
from patera import Request
from patera.email import EmailClient
from app.models import User

if TYPE_CHECKING:
    from app import App


class Mail(EmailClient["App"]):
    async def query_email_addresses(self, req: Request, query: str) -> dict[str, str]:
        users = await User.query().filter(User.email.contains(query)).limit(20).all()
        return {user.email: user.username for user in users}
