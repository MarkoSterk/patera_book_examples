import asyncio
from patera import HttpStatus, Request, Response
from patera.controller import Controller, path, get, post, socket


@path("/")
class Features(Controller):
    @get("/")
    async def index(self, req: Request) -> Response:
        return await req.res.html("index.html", {"name": "Ada"})

    @get("/download.csv")
    async def download(self, req: Request) -> Response:
        return req.res.csv("name,visits\nAda,3\n").set_header(
            "Content-Disposition", 'attachment; filename="visits.csv"')

    @get("/problem")
    async def problem(self, req: Request) -> Response:
        return req.res.problem("Missing", "No such resource", HttpStatus.NOT_FOUND, instance=req.path)

    @post("/preferences")
    async def preferences(self, req: Request) -> Response:
        return req.res.redirect(self.app.url_for("Features.index")).set_cookie("theme", "dark")

    @get("/clear-cookie")
    async def clear_cookie(self, req: Request) -> Response:
        return req.res.no_content().delete_cookie("theme")

    @get("/progress")
    async def progress(self, req: Request) -> Response:
        async def lines():
            for number in range(1, 4):
                yield f"Step {number}\n"
                await asyncio.sleep(0)
        return req.res.stream_text(lines())

    @get("/records")
    async def records(self, req: Request) -> Response:
        return req.res.ndjson([{"id": 1}, {"id": 2}])

    @socket("/live/echo")
    async def echo(self, req: Request):
        message = await req.receive()
        if message["type"] != "websocket.connect":
            return
        await req.accept()
        while True:
            message = await req.receive()
            if message["type"] == "websocket.disconnect":
                break
            if message["type"] == "websocket.receive" and message.get("text") is not None:
                await req.send({"type": "websocket.send", "text": message["text"]})
