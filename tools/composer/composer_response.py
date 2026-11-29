"""HTTP response framing shared by the Composer request handlers."""

import json
from http.server import BaseHTTPRequestHandler


class ComposerResponseHandler(BaseHTTPRequestHandler):
    def send_data(self, body: bytes, mime: str, status: int = 200, *,
                  cache_control: str = "no-cache") -> None:
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(body)

    def reply(self, value: object, status: int = 200) -> None:
        self.send_data(json.dumps(value).encode(), "application/json", status)
