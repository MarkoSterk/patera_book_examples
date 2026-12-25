import jwt

from patera import Request
from patera.auth import Authentication, AuthUtils
from patera.middleware import middleware

COOKIE = "hello_token"


@middleware
class TokenAuth(Authentication):
    async def user_loader(self, req: Request) -> str | None:
        token = req.headers.get("authorization", "").removeprefix("Bearer ")
        try:
            claims = AuthUtils.validate_jwt_token(
                token or req.cookies.get(COOKIE, ""), self.app.configs.SECRET_KEY
            )
        except jwt.InvalidTokenError:
            return None
        return claims["sub"]

    async def roles_loader(self, user: str) -> list[str]:
        return []
