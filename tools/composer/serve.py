"""Serve the production composer on a local browser."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer



from midi_preview import roll_data
from preview_samples import local_asset
from preview_packs import install_pack
from composer_inputs import genres, import_subject
from subject_generator.subject_dcp_flat_library import flat_entries
from composer_preview import PREVIEW_ROUTES
from composer_jobs import UPLOADS, Jobs
from composer_artifacts import artifact
from composer_audition import audition_file

class ComposerHandler(BaseHTTPRequestHandler):
    jobs = Jobs()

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

    def do_POST(self) -> None:
        try:  # lawcheck: L001 invalid user input must become a recoverable HTTP response
            assert self.headers.get("Content-Type") == "application/json", "Expected JSON."
            size = int(self.headers["Content-Length"])
            max_size = 550000 if self.path in {"/subject", "/load-brief"} else 8192
            assert 0 < size <= max_size, "Invalid request size."
            data = json.loads(self.rfile.read(size))
            assert isinstance(data, dict), "Expected a JSON object."
            self.post(data)
        except (AssertionError, ValueError, TypeError, OSError) as error:
            self.reply({"error": str(error)}, 400)

    def post(self, data: dict) -> None:
        if self.path == "/preview-pack":
            self.reply(install_pack(data.get("instrument")))
            return
        if handler := PREVIEW_ROUTES.get(self.path):
            self.reply(handler(data))
            return
        if self.path == "/subject":
            self.reply(import_subject(data, UPLOADS))
            return
        if self.path == "/compose":
            self.reply({"run": self.jobs.compose(data)})
            return
        if self.path in {"/audition", "/publish"}:
            run = data.get("run")
            assert isinstance(run, str), "Choose a completed run."
            action = self.jobs.audition if self.path == "/audition" else self.jobs.publish
            action(run)
            self.reply({"run": run})
            return
        self.reply({"error": "Unknown command."}, 404)

    def do_GET(self) -> None:
        if (asset := local_asset(self.path)) is not None:
            self.send_data(*asset, cache_control=(
                "private, max-age=31536000, immutable" if asset[1] == "audio/wav" else "no-cache"))
            return
        if self.path == "/genres":
            self.reply(genres())
            return
        parts = self.path.strip("/").split("/", 1)
        if len(parts) == 2 and self.get_run(*parts):
            return
        self.reply({"error": "Output unavailable."}, 404)

    def get_run(self, run: str, item: str) -> bool:
        if (folder := self.jobs.folders.get(run)) is None:
            return False
        progress = self.jobs.progress(run=run, kind=item)
        if progress is not None:
            self.reply(progress)
            return True
        if item == "roll" and (roll := roll_data(folder)) is not None:
            self.reply(roll)
            return True
        result = artifact(audition_file(folder, item, self.jobs.processes.get((run, "audition"))),
                          "flac" if item == "audition-audio" else item)
        if result is None:
            return False
        self.send_data(*result)
        return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8793, help="Local test override (production default: %(default)s).")
    args = parser.parse_args()
    # Parse the subject catalogue before the first request: cold it takes seconds (longer on a busy machine), and a
    # Subject tab or Brief preview that paid for it timed out.
    flat_entries()
    with ThreadingHTTPServer(("127.0.0.1", args.port), ComposerHandler) as server:
        print(f"Composer at http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
