from patera import MediaType, Request, Response
from patera.controller import (
    Controller, Cookies, Headers, get, path, produces,
)
from app import App
from app.schemas.client import ClientHeaders, Preferences


@path("/api/v1/client")
class ClientApi(Controller[App]):
    @get("/")
    @produces(MediaType.APPLICATION_JSON)
    async def describe(
        self, req: Request,
        headers: Headers[ClientHeaders],
        prefs: Cookies[Preferences],
    ) -> Response:
        return req.res.json({
            "user_agent": headers.user_agent,
            "request_id": str(headers.request_id or ""),
            "languages": headers.accept_language,
            "theme": prefs.theme,
        })
