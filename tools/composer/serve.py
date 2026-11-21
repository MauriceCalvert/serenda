"""Serve the production composer on a local browser."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path



from midi_preview import roll_data
from composer_inputs import genres, import_subject, preview
from composer_jobs import RUNS, Jobs, artifact

class ComposerHandler(BaseHTTPRequestHandler):
    jobs = Jobs()
    imports: dict[str, dict] = {}

    def send_data(self, body: bytes, mime: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def reply(self, value: object, status: int = 200) -> None:
        self.send_data(json.dumps(value).encode(), "application/json", status)

    def do_POST(self) -> None:
        try:  # lawcheck: L001 invalid user input must become a recoverable HTTP response
            assert self.headers.get("Content-Type") == "application/json", "Expected JSON."
            size = int(self.headers["Content-Length"])
            max_size = 550000 if self.path == "/subject" else 8192
            assert 0 < size <= max_size, "Invalid request size."
            data = json.loads(self.rfile.read(size))
            assert isinstance(data, dict), "Expected a JSON object."
            self.post(data)
        except (AssertionError, ValueError, TypeError, OSError) as error:
            self.reply({"error": str(error)}, 400)

    def post(self, data: dict) -> None:
        if self.path == "/preview":
            self.reply(preview(data))
            return
        if self.path == "/subject":
            imported = import_subject(data, RUNS / "uploads")
            self.imports[imported["import_token"]] = imported
            self.reply({key: imported[key] for key in ("import_token", "filename")})
            return
        if self.path == "/compose":
            self.reply({"run": self.jobs.compose(data, self.imports)})
            return
        if self.path == "/publish":
            run = data.get("run")
            assert isinstance(run, str), "Choose a completed run."
            self.jobs.publish(run)
            self.reply({"run": run})
            return
        self.reply({"error": "Unknown command."}, 404)

    def do_GET(self) -> None:
        if self.path in {"/", "/roll.js", "/app.js"}:
            name = "index.html" if self.path == "/" else self.path[1:]
            mime = "text/html" if name.endswith(".html") else "text/javascript"
            self.send_data(Path(__file__).with_name(name).read_bytes(), mime + "; charset=utf-8")
            return
        if self.path == "/genres":
            self.reply(genres())
            return
        parts = self.path.strip("/").split("/")
        if len(parts) == 2 and self.get_run(*parts):
            return
        self.reply({"error": "Output unavailable."}, 404)

    def get_run(self, run: str, item: str) -> bool:
        if (run, "compose") not in self.jobs.processes:
            return False
        folder = RUNS / run
        progress = self.jobs.progress(run=run, kind=item)
        if progress is not None:
            self.reply(progress)
            return True
        if item == "roll" and (roll := roll_data(folder)) is not None:
            self.reply(roll)
            return True
        result = artifact(folder, item)
        if result is None:
            return False
        self.send_data(*result)
        return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), ComposerHandler) as server:
        print(f"Composer at http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
