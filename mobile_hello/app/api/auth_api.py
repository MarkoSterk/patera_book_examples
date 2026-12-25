import asyncio
import importlib.util
import time
from typing import TYPE_CHECKING

import bcrypt
import jwt
from app.database import User, UserRepository
from app.middleware.token_auth import COOKIE
from pydantic import BaseModel

from patera import HttpStatus, MediaType, Request, Response, abort
from patera.auth import AuthUtils, login_required
from patera.controller import (
    Controller,
    RequestBody,
    consumes,
    get,
    path,
    post,
    produces,
)
from patera.database.sql import transactional
from patera.injectable import Inject

if TYPE_CHECKING:
    from app import App  # noqa: F401 - used in quoted generic bases


class SignIn(BaseModel):
    name: str
    password: str


class AuthCheck(BaseModel):
    bcrypt: str
    cryptography_installed: bool
    password_hash_ms: int
    password_matches: bool
    wrong_password_matches: bool
    cookie_value: str
    changed_cookie_rejected: bool
    jwt_subject: str
    changed_jwt_rejected: bool
    # Only for the page's request to /api/auth/me. A real application gives a
    # token to a user who signed in.
    token: str


@path("/api/auth")
class AuthApi(Controller["App"]):
    users: Inject[UserRepository]

    @get("/check")
    @produces(MediaType.APPLICATION_JSON)
    async def check(self, req: Request) -> Response:
        """Tries every AuthUtils helper on this device."""
        secret = self.app.configs.SECRET_KEY

        started = time.perf_counter()
        # Slow on purpose, so not on the event loop.
        hashed = await asyncio.to_thread(AuthUtils.create_password_hash, "pässword")
        hash_ms = round((time.perf_counter() - started) * 1000)
        matches = await asyncio.to_thread(
            AuthUtils.check_password_hash, "pässword", hashed
        )
        wrong = await asyncio.to_thread(AuthUtils.check_password_hash, "other", hashed)

        signed = AuthUtils.create_signed_cookie_value("Žiga|7", secret)
        token = AuthUtils.create_jwt_token({"sub": "ana"}, secret, expires_in=60)
        return req.res.json(
            AuthCheck(
                bcrypt=bcrypt.__version__,
                cryptography_installed=bool(importlib.util.find_spec("cryptography")),
                password_hash_ms=hash_ms,
                password_matches=matches,
                wrong_password_matches=wrong,
                cookie_value=AuthUtils.decode_signed_cookie(signed, secret, max_age=60),
                changed_cookie_rejected=self.rejects(
                    ValueError, AuthUtils.decode_signed_cookie, "x" + signed
                ),
                jwt_subject=AuthUtils.validate_jwt_token(token, secret)["sub"],
                changed_jwt_rejected=self.rejects(
                    jwt.InvalidTokenError, AuthUtils.validate_jwt_token, token[:-4]
                ),
                token=token,
            )
        )

    @get("/me")
    @login_required()
    @produces(MediaType.APPLICATION_JSON)
    async def me(self, req: Request) -> Response:
        return req.res.json({"user": req.user})

    @post("/sign-in")
    @consumes(MediaType.APPLICATION_JSON)
    @produces(MediaType.APPLICATION_JSON)
    @transactional
    async def sign_in(self, req: Request, data: RequestBody[SignIn]) -> Response:
        """Makes the account at the first sign-in; later the password must match."""
        user = await self.users.query.where(User.name == data.name).first()
        if user is None:
            hashed = await asyncio.to_thread(
                AuthUtils.create_password_hash, data.password
            )
            await self.users.create_and_flush(name=data.name, password_hash=hashed)
        elif not await asyncio.to_thread(
            AuthUtils.check_password_hash, data.password, user.password_hash
        ):
            abort("Wrong password.", HttpStatus.UNAUTHORIZED)
        days = 30 * 24 * 3600
        token = AuthUtils.create_jwt_token(
            {"sub": data.name}, self.app.configs.SECRET_KEY, expires_in=days
        )
        req.res.set_cookie(COOKIE, token, max_age=days, same_site="Strict")
        return req.res.json({"user": data.name, "new": user is None})

    @post("/sign-out")
    async def sign_out(self, req: Request) -> Response:
        return req.res.no_content().set_cookie(COOKIE, "", max_age=0)

    def rejects(self, error: type[Exception], decode, value: str) -> bool:
        try:
            decode(value, self.app.configs.SECRET_KEY)
        except error:
            return True
        return False
