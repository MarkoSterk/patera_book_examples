from uuid import uuid4

from pydantic import BaseModel, Field
from patera import Request, Response
from patera.controller import Headers
from patera.ctx import current_request
from patera.middleware import MiddlewareBase, middleware


class TraceHeaders(BaseModel):
    x_request_id: str | None = Field(default=None, pattern="^[0-9a-f]{32}$")


@middleware(order=10)
class RequestIdMiddleware(MiddlewareBase):
    async def middleware(
        self, req: Request, trace: Headers[TraceHeaders],
    ) -> Response:
        request_id = trace.x_request_id or uuid4().hex
        current_request.set("request_id", request_id)
        res = await self.next(req)
        res.set_header("X-Request-ID", request_id)
        return res
