import getpass
from typing import TYPE_CHECKING
from patera.cli import CLIController, cli_controller, command
from patera.database.sql import cli_session
from patera.injectable import Inject
from app.services import AccountService

if TYPE_CHECKING:
    from app import App


@cli_controller(name="accounts")
class AccountsCLI(CLIController["App"]):
    accounts: Inject[AccountService]  # Shared account service.

    @command("create-admin", help="create-admin EMAIL DISPLAY_NAME")
    @cli_session("blog")
    async def create_admin(self, email: str, username: str) -> None:
        password = getpass.getpass("Password: ")
        await self.accounts.create_admin(email, username, password)
        print(f"Created administrator {email.lower()}")
