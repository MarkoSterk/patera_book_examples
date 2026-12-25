"""A stand-in for the remote catalogue, for trying the example locally."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ITEMS = {7: {"id": 7, "title": "A notebook"}}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        name = self.path.partition("?")[0].removeprefix("/items/")
        item = ITEMS.get(int(name)) if name.isdigit() else None
        self.answer(200 if item else 404, item or {"message": "not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        item = {"id": max(ITEMS) + 1, "title": body["title"]}
        ITEMS[item["id"]] = item
        self.answer(201, item)

    def answer(self, status: int, data: dict) -> None:
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 5001), Handler).serve_forever()
