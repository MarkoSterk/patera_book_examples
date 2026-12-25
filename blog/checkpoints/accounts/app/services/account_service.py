import asyncio
import secrets
from datetime import timedelta
from http.cookies import SimpleCookie
from typing import TYPE_CHECKING
from patera import HttpStatus, Request, Service
from patera.auth import AuthUtils
from patera.ctx import current_request
from patera.injectable import Inject
from app.exceptions import BlogError
from app.models import LoginSession, Outbox, User
from app.repositories import Users
from app.schemas import LoginInput, RegisterInput
from app.utils import BlogTime, SessionToken

if TYPE_CHECKING:
    from app import App


class AccountService(Service["App"]):
    users: Inject[Users]

    def init(self) -> None:
        # Precomputed bcrypt hash; used only for absent-user timing.
        self.dummy_hash = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxTibCxPYdLKTrQDqTeIkCN/K8a"

    async def create_admin(self, email: str, username: str, password: str) -> User:
        data = RegisterInput(email=email, username=username, password=password)
        return await self._create(data, "admin", "Account already exists; no role was changed")

    async def register(self, data: RegisterInput) -> User:
        user = await self._create(data, "reader", "An account with this email already exists")
        self.users.session.add(Outbox(
            recipient=user.email, subject="Welcome to Small Pages",
            body=f"Hello {user.username}, your account is ready.",
        ))
        return user

    async def _create(self, data: RegisterInput, role: str, taken: str) -> User:
        email = str(data.email).lower()
        if await self.users.exists(email=email):
            raise BlogError(taken, HttpStatus.CONFLICT)
        hashed = await asyncio.to_thread(AuthUtils.create_password_hash, data.password)
        return await self.users.create_and_flush(
            email=email, username=data.username, password_hash=hashed, role=role,
        )

    async def login(self, data: LoginInput) -> tuple[User, str, str]:
        user = await self.users.get_one_by(email=str(data.email).lower())
        # A fixed-cost check is performed even when the account does not exist.
        hashed = user.password_hash if user else self.dummy_hash
        valid = await asyncio.to_thread(AuthUtils.check_password_hash, data.password, hashed)
        if user is None or not valid:
            raise BlogError("Invalid email or password", HttpStatus.UNAUTHORIZED)
        token = SessionToken.create()
        session = LoginSession(
            token_hash=SessionToken.digest(token), user_id=user.id,
            csrf=secrets.token_hex(32),
            expires_at=BlogTime.utc_now() + timedelta(
                seconds=self.app.configs.SESSION_SECONDS),
        )
        self.users.session.add(session)
        await self.users.flush()
        return user, token, session.csrf

    async def logout(self) -> None:
        await self.users.session.delete(current_request.get("login_session"))

    async def change_role(self, administrator: User, user_id: int, role: str) -> User:
        if user_id == administrator.id:
            raise BlogError("Use another administrator to change your own role")
        user = await self.users.get(user_id)
        if user is None:
            raise BlogError("Account not found", HttpStatus.NOT_FOUND)
        user.role = role
        await self.users.flush()
        return user

    async def from_request(self, req: Request) -> User | None:
        cookies = SimpleCookie()
        try:
            cookies.load(req.headers.get("cookie", ""))
            token = cookies["blog_session"].value if "blog_session" in cookies else ""
            digest = SessionToken.digest(token) if token else ""
        except (ValueError, UnicodeError):
            return None
        if not digest:
            return None
        session = await LoginSession.query().filter_by(token_hash=digest).one_or_none()
        if session is None or session.expires_at <= BlogTime.utc_now():
            return None
        user = await self.users.get(session.user_id)
        if user:
            current_request.set("login_session", session)
        return user

    def require_csrf(self, req: Request) -> None:
        session = current_request.get("login_session")
        supplied = req.headers.get("x-csrf-token", "")
        if session is None or not secrets.compare_digest(
            session.csrf.encode(), supplied.encode()
        ):
            raise BlogError("CSRF token missing or invalid", HttpStatus.FORBIDDEN)
