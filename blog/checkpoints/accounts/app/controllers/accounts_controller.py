from typing import TYPE_CHECKING
from patera import HttpStatus, MediaType, Request, Response
from patera.auth import login_required, role_required
from patera.controller import (
    Controller, Descriptor, RequestBody, consumes, get, open_api_docs, patch,
    path, post, produces,
)
from patera.ctx import current_request
from patera.database.sql import transactional
from patera.injectable import Inject
from app.schemas import (
    AccountResponse, LoginInput, LoginResponse, ProfileResponse, RegisterInput,
    RoleInput,
)
from app.services import AccountService

if TYPE_CHECKING:
    from app import App


@path("/api/accounts")
class Accounts(Controller["App"]):
    accounts: Inject[AccountService]

    @post("/register")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.CREATED)
    @open_api_docs(
        Descriptor(HttpStatus.FORBIDDEN, "Request sent from another site"),
        Descriptor(HttpStatus.CONFLICT, "Email already registered"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid registration"),
    )
    @transactional
    async def register(
        self, req: Request, data: RequestBody[RegisterInput],
    ) -> Response[AccountResponse]:
        user = await self.accounts.register(data)
        return req.res.json(AccountResponse.model_validate(user))

    @post("/login")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Invalid email or password"),
        Descriptor(HttpStatus.FORBIDDEN, "Request sent from another site"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Invalid login fields"),
    )
    @transactional
    async def login(
        self, req: Request, data: RequestBody[LoginInput],
    ) -> Response[LoginResponse]:
        user, token, csrf = await self.accounts.login(data)
        return req.res.json(LoginResponse(id=user.id, csrf=csrf)).set_cookie(
            "blog_session", token, max_age=self.app.configs.SESSION_SECONDS,
            secure=self.app.configs.COOKIE_SECURE, http_only=True, same_site="Lax",
        )

    @get("/me")
    @login_required()
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(Descriptor(HttpStatus.UNAUTHORIZED, "Login required"))
    async def me(self, req: Request) -> Response[ProfileResponse]:
        return req.res.json(ProfileResponse(
            id=req.user.id, username=req.user.username, role=req.user.role,
            csrf=current_request.get("login_session").csrf,
        ))

    @post("/logout")
    @login_required()
    @produces(MediaType.APPLICATION_JSON, HttpStatus.NO_CONTENT)
    @open_api_docs(
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Missing or invalid CSRF token"),
    )
    @transactional
    async def logout(self, req: Request) -> Response:
        self.accounts.require_csrf(req)
        await self.accounts.logout()
        return req.res.no_content().delete_cookie(
            "blog_session", secure=self.app.configs.COOKIE_SECURE, same_site="Lax",
        )

    @patch("/<int:user_id>/role")
    @role_required("admin")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON, HttpStatus.OK)
    @open_api_docs(
        Descriptor(HttpStatus.BAD_REQUEST, "Administrators cannot change their own role"),
        Descriptor(HttpStatus.UNAUTHORIZED, "Login required"),
        Descriptor(HttpStatus.FORBIDDEN, "Not an administrator, or an invalid CSRF token"),
        Descriptor(HttpStatus.NOT_FOUND, "Account not found"),
        Descriptor(HttpStatus.UNPROCESSABLE_ENTITY, "Unknown role"),
    )
    @transactional
    async def role(
        self, req: Request, user_id: int, data: RequestBody[RoleInput],
    ) -> Response[AccountResponse]:
        self.accounts.require_csrf(req)
        user = await self.accounts.change_role(req.user, user_id, data.role)
        return req.res.json(AccountResponse.model_validate(user))
