"""Serenda lab server — knob UI + YAML editor over the composition pipeline.

Usage:
    python tools/lab/serve.py [--port 8765]

Serves static/index.html and a small JSON API; composes run one at a time
(a lock serialises the shadow build + subprocess). The compose/knob path
keeps the real source tree read-only (see lab_core). The yaml-editor tab
adds the one deliberate writer — the ``/api/yaml/commit`` route — which
delegates to yaml_editor (the lab's single ruamel.yaml user) and only ever
writes a file the editable-scope predicate admits. This module itself stays
stdlib only; ruamel lives behind yaml_editor.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import lab_core
import yaml_editor

STATIC_DIR: Path = lab_core.LAB_DIR / "static"
_compose_lock: threading.Lock = threading.Lock()
_jobs: dict[str, dict] = {}
_jobs_guard: threading.Lock = threading.Lock()
_job_seq: int = 0
# Terminal (done/error) jobs are RETAINED after the client reads them, so
# a poll whose HTTP response never arrived can be retried and still
# recover the result. Memory is bounded by evicting oldest-first once more
# than this many terminal jobs accumulate.
_JOB_RETENTION: int = 32


def _evict_terminal_jobs() -> None:
    """Drop the oldest terminal jobs beyond _JOB_RETENTION.

    Caller must hold _jobs_guard. Running jobs are never evicted; job ids
    are ``j<seq>`` with seq monotonic, so integer order is age order.
    """
    terminal: list[str] = sorted(
        (jid for jid, job in _jobs.items() if job["status"] != "running"),
        key=lambda jid: int(jid[1:]),
    )
    for jid in terminal[: max(0, len(terminal) - _JOB_RETENTION)]:
        _jobs.pop(jid, None)


def _api_compose(body: dict) -> dict:
    """Submit a compose as a background job and return its id.

    v1.3 pieces can take minutes; browsers kill fetches that receive
    no bytes for ~5 minutes, so the request must return immediately
    and the client polls /api/job/<id>."""
    global _job_seq
    brief: dict = body["brief"]
    assert isinstance(brief, dict) and "genre" in brief, "brief.genre is required"
    seeds_raw: object = body.get("seeds") or [int(brief.get("seed", 42))]
    assert isinstance(seeds_raw, list) and seeds_raw, "seeds must be a non-empty list"
    seeds: list[int] = [int(s) for s in seeds_raw]
    overrides: dict = body.get("overrides", {})
    assert isinstance(overrides, dict), "overrides must be an object"
    tempo: int = int(body.get("tempo_bpm", 96))
    bars_raw: object = body.get("total_bars")
    bars: int | None = int(bars_raw) if bars_raw else None
    with _jobs_guard:
        _job_seq += 1
        job_id: str = f"j{_job_seq}"
        _jobs[job_id] = {"status": "running"}
        _evict_terminal_jobs()

    def _work() -> None:
        # Thread boundary: a failure must land in the job record the
        # client is polling, not die silently in a daemon thread.
        try:
            with _compose_lock:
                records: list[dict] = lab_core.compose_batch(
                    brief=brief,
                    tempo_bpm=tempo,
                    total_bars=bars,
                    overrides=overrides,
                    seeds=seeds,
                )
            result: dict = {"status": "done", "runs": records}
        except Exception as exc:  # noqa: BLE001
            result = {"status": "error",
                      "error": f"{type(exc).__name__}: {exc}"}
        with _jobs_guard:
            _jobs[job_id] = result

    threading.Thread(target=_work, daemon=True).start()
    return {"job": job_id}


def _api_job(job_id: str) -> dict:
    # Idempotent: terminal jobs are retained (evicted oldest-first at
    # submit time), so a retried poll after a dropped response still
    # recovers the result instead of failing with "Unknown job".
    job: dict | None = _jobs.get(job_id)
    assert job is not None, f"Unknown job: {job_id}"
    return job


def _api_audition(body: dict) -> dict:
    brief: dict = body["brief"]
    assert isinstance(brief, dict) and "genre" in brief, "brief.genre is required"
    seeds_raw: object = body.get("seeds")
    assert isinstance(seeds_raw, list) and seeds_raw, "seeds must be a non-empty list"
    overrides: dict = body.get("overrides", {})
    assert isinstance(overrides, dict), "overrides must be an object"
    with _compose_lock:
        candidates: list[dict] = lab_core.audition_batch(
            brief=brief,
            overrides=overrides,
            seeds=[int(s) for s in seeds_raw],
            tempo_bpm=int(body.get("tempo_bpm", 96)),
        )
    return {"candidates": candidates}


def _api_yaml_preview(body: dict) -> dict:
    """SHADOW-mode preview for the yaml editor: compose the brief with the
    edit applied to a throwaway shadow, source untouched. Submitted as a
    background job exactly like /api/compose (a structural edit recomposes,
    which can take minutes); the client polls /api/job/<id> and reuses the
    same runs/roll flow."""
    global _job_seq
    rel: str = body["path"]
    edited: dict = body["model"]
    base_sha: str = body["base_sha256"]
    brief: dict = body["brief"]
    assert isinstance(brief, dict) and "genre" in brief, "brief.genre is required"
    seeds_raw: object = body.get("seeds") or [int(brief.get("seed", 42))]
    assert isinstance(seeds_raw, list) and seeds_raw, "seeds must be a non-empty list"
    seeds: list[int] = [int(s) for s in seeds_raw]
    tempo: int = int(body.get("tempo_bpm", 96))
    bars_raw: object = body.get("total_bars")
    bars: int | None = int(bars_raw) if bars_raw else None
    with _jobs_guard:
        _job_seq += 1
        job_id: str = f"j{_job_seq}"
        _jobs[job_id] = {"status": "running"}
        _evict_terminal_jobs()

    def _work() -> None:
        # Thread boundary: a failure must land in the polled job record, not
        # die silently in a daemon thread (mirrors _api_compose).
        try:
            with _compose_lock:
                records: list[dict] = yaml_editor.shadow_preview(
                    rel=rel, edited=edited, base_sha=base_sha, brief=brief,
                    tempo_bpm=tempo, total_bars=bars, seeds=seeds,
                )
            result: dict = {"status": "done", "runs": records}
        except Exception as exc:  # noqa: BLE001
            result = {"status": "error",
                      "error": f"{type(exc).__name__}: {exc}"}
        with _jobs_guard:
            _jobs[job_id] = result

    threading.Thread(target=_work, daemon=True).start()
    return {"job": job_id}


def _api_run_notes(run_id: int) -> dict:
    run_dir: Path = lab_core.run_dir_for(run_id=run_id)
    record: dict = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    note_path: Path = Path(record["note_path"])
    return {
        "id": run_id,
        "tempo_bpm": record["tempo_bpm"],
        "total_bars": record["total_bars"],
        "notes": lab_core.parse_note_file(path=note_path),
    }


def _api_run_open(run_id: int) -> dict:
    run_dir: Path = lab_core.run_dir_for(run_id=run_id)
    record: dict = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    mid_path: Path = Path(record["mid_path"])
    assert mid_path.exists(), f"MIDI file missing: {mid_path}"
    os.startfile(str(mid_path))  # Windows system player
    return {"opened": str(mid_path)}


def _api_audition_open(name: str) -> dict:
    assert name.isalnum(), f"Bad audition name: {name!r}"
    mid_path: Path = lab_core.AUDITIONS_DIR / f"{name}.mid"
    assert mid_path.exists(), f"Audition MIDI missing: {mid_path}"
    os.startfile(str(mid_path))  # Windows system player
    return {"opened": str(mid_path)}


class LabHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        # Log only compose submissions; static reads and /api/job polling
        # are noise. The stdlib writes to sys.stderr, which is None under
        # pythonw.exe (no console). Writing there raises mid-response and
        # aborts the request — that surfaced in the browser as a "Failed
        # to fetch" on /api/compose, the one route this override logs. A
        # logging side-effect must never kill a request.
        if not (args and "/api/compose" in str(args[0])):
            return
        if sys.stderr is None:
            return
        super().log_message(format, *args)

    def do_HEAD(self) -> None:  # noqa: N802 (health probes from browsers/tools)
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, payload: object, code: int = 200) -> None:
        self._send(
            code=code,
            body=json.dumps(payload).encode("utf-8"),
            ctype="application/json; charset=utf-8",
        )

    def _fail(self, message: str, code: int = 400) -> None:
        self._send_json(payload={"error": message}, code=code)

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        url = urlparse(self.path)
        q: dict[str, list[str]] = parse_qs(url.query)
        route: str = url.path
        if route in ("/", "/index.html"):
            page: Path = STATIC_DIR / "index.html"
            self._send(200, page.read_bytes(), "text/html; charset=utf-8")
            return
        if route == "/api/meta":
            self._guard(lambda: self._send_json({
                **lab_core.meta(),
                "hq": lab_core.fluidsynth_available(),
                "soundfonts": lab_core.list_soundfonts(),
            }))
            return
        if route.startswith("/api/audition/") and route.endswith("/wav"):
            def _audition_wav() -> None:
                name: str = route.split("/")[3]
                assert name.isalnum(), f"Bad audition name: {name!r}"
                mid: Path = lab_core.AUDITIONS_DIR / f"{name}.mid"
                wav: Path = lab_core.render_wav(
                    mid_path=mid, sf2_name=q.get("sf", [""])[0],
                )
                self._send(200, wav.read_bytes(), "audio/wav")
            self._guard(_audition_wav)
            return
        if route == "/api/manifest":
            affect: str = q.get("affect", ["Freude"])[0]
            genre: str = q.get("genre", ["invention"])[0]
            self._guard(lambda: self._send_json(
                lab_core.build_manifest(affect=affect, genre=genre),
            ))
            return
        if route == "/api/yaml/files":
            self._guard(lambda: self._send_json(
                {"files": yaml_editor.list_editable_files()},
            ))
            return
        if route == "/api/yaml/file":
            self._guard(lambda: self._send_json(
                yaml_editor.build_model(rel=q.get("path", [""])[0]),
            ))
            return
        if route == "/api/runs":
            self._guard(lambda: self._send_json({"runs": lab_core.list_runs()}))
            return
        if route == "/api/presets":
            self._guard(lambda: self._send_json({"presets": lab_core.list_presets()}))
            return
        if route == "/api/subjects":
            self._guard(lambda: self._send_json(
                {"subjects": lab_core.list_subjects()},
            ))
            return
        if route == "/api/gestures/counts":
            self._guard(lambda: self._send_json(self._gesture_counts()))
            return
        if route.startswith("/api/job/"):
            self._guard(lambda: self._send_json(
                _api_job(job_id=route.split("/")[3]),
            ))
            return
        if route.startswith("/api/run/"):
            parts: list[str] = route.split("/")
            if len(parts) == 5 and parts[4] == "notes":
                self._guard(lambda: self._send_json(
                    _api_run_notes(run_id=int(parts[3])),
                ))
                return
            if len(parts) == 5 and parts[4] == "mid":
                record: dict = json.loads(
                    (lab_core.run_dir_for(run_id=int(parts[3])) / "run.json")
                    .read_text(encoding="utf-8"),
                )
                self._send(200, Path(record["mid_path"]).read_bytes(), "audio/midi")
                return
            if len(parts) == 5 and parts[4] == "wav":
                def _run_wav() -> None:
                    run_id: int = int(parts[3])
                    sf: str = q.get("sf", [""])[0]
                    # An intensity query re-humanises the run at that value
                    # (no recompose) and renders it; otherwise the stored
                    # genre-default .mid is rendered.
                    if "intensity" in q:
                        wav: Path = lab_core.rehumanise_wav(
                            run_id=run_id,
                            intensity=float(q["intensity"][0]),
                            sf2_name=sf,
                        )
                        self._send(200, wav.read_bytes(), "audio/wav")
                        return
                    rec: dict = json.loads(
                        (lab_core.run_dir_for(run_id=run_id) / "run.json")
                        .read_text(encoding="utf-8"),
                    )
                    wav = lab_core.render_wav(
                        mid_path=Path(rec["mid_path"]), sf2_name=sf,
                    )
                    self._send(200, wav.read_bytes(), "audio/wav")
                self._guard(_run_wav)
                return
        self._fail(message=f"Unknown route: {route}", code=404)

    def do_POST(self) -> None:  # noqa: N802 (http.server API)
        url = urlparse(self.path)
        length: int = int(self.headers.get("Content-Length", "0"))
        body: dict = json.loads(self.rfile.read(length) or b"{}")
        route: str = url.path
        if route == "/api/compose":
            self._guard(lambda: self._send_json(_api_compose(body=body)))
            return
        if route == "/api/yaml/preview":
            self._guard(lambda: self._send_json(_api_yaml_preview(body=body)))
            return
        if route == "/api/yaml/diff":
            self._guard(lambda: self._send_json(yaml_editor.diff_only(
                rel=body["path"], edited=body["model"],
                expect_sha=body["base_sha256"],
            )))
            return
        if route == "/api/yaml/commit":
            self._guard(lambda: self._send_json(yaml_editor.commit_to_source(
                rel=body["path"], edited=body["model"],
                expect_sha=body["base_sha256"],
            )))
            return
        if route == "/api/subjects/audition":
            self._guard(lambda: self._send_json(_api_audition(body=body)))
            return
        if route == "/api/subjects/save":
            self._guard(lambda: self._send_json({
                "saved": str(lab_core.save_subject(
                    name=body["name"], payload=body["subject"],
                )),
            }))
            return
        if route == "/api/subjects/verify":
            def _verify() -> None:
                with _compose_lock:
                    result: dict = lab_core.verify_subject(name=body["name"])
                self._send_json(result)
            self._guard(_verify)
            return
        if route == "/api/subjects/delete":
            self._guard(lambda: (
                lab_core.delete_subject(name=body["name"]),
                self._send_json({"deleted": body["name"]}),
            ))
            return
        if route == "/api/preset":
            self._guard(lambda: self._send_json({
                "saved": str(lab_core.save_preset(
                    name=body["name"],
                    payload={k: body[k] for k in ("brief", "overrides") if k in body},
                )),
            }))
            return
        if route.startswith("/api/run/") and route.endswith("/open"):
            run_id: int = int(route.split("/")[3])
            self._guard(lambda: self._send_json(_api_run_open(run_id=run_id)))
            return
        if route.startswith("/api/audition/") and route.endswith("/open"):
            name: str = route.split("/")[3]
            self._guard(lambda: self._send_json(_api_audition_open(name=name)))
            return
        self._fail(message=f"Unknown route: {route}", code=404)

    def _guard(self, fn) -> None:
        # The one deliberate try/except: an assertion in lab/pipeline code
        # must reach the browser as a readable error, not kill the server.
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            self._fail(message=f"{type(exc).__name__}: {exc}", code=500)

    def _gesture_counts(self) -> dict:
        # Per-composer reusable-gesture counts by occurrence floor, produced by
        # gestures/tools/gesture_counts.py. The lab only reads this data file --
        # the gesture-mining pipeline (separate, vendored under gestures/) owns
        # producing it.
        path: Path = lab_core.LAB_DIR.parent.parent / "gestures" / "out" / "gesture_counts.json"
        assert path.exists(), (
            f"gesture counts not generated -- run "
            f"gestures/tools/gesture_counts.py (expected {path})"
        )
        return json.loads(path.read_text(encoding="utf-8"))


class LabServer(ThreadingHTTPServer):
    # Exclusive bind: with the stdlib default (allow_reuse_address) two
    # lab instances can BOTH bind the port on Windows and requests
    # route to either — a stale instance then serves old code or hangs
    # clicks when it dies. A second instance must fail loudly instead.
    allow_reuse_address = False


def main() -> int:
    parser = argparse.ArgumentParser(description="S\u00e9renda lab server")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = LabServer(("127.0.0.1", args.port), LabHandler)
    print(f"S\u00e9renda lab: http://127.0.0.1:{args.port}/  (Ctrl+C to stop)")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
