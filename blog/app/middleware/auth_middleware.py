from typing import TYPE_CHECKING
from patera import Request
from patera.admin import Permissions
from patera.auth import Authentication
from patera.injectable import Inject
from patera.middleware import middleware
from app.models import User
from app.services import AccountService

if TYPE_CHECKING:
    from app import App


@middleware
class BlogAuth(Authentication["App"]):
    accounts: Inject[AccountService]

    async def user_loader(self, req: Request) -> User | None:
        return await self.accounts.from_request(req)

    async def roles_loader(self, user: User) -> list[str]:
        roles = [user.role]
        if user.role == "admin":
            roles.extend(permission.value for permission in Permissions)
        return roles
