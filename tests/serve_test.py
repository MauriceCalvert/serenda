"""Lab server checks — the request logger must never abort a request.

Regression guard for the "Failed to fetch" on /api/compose: under
pythonw.exe (no console) sys.stderr is None, and LabHandler.log_message
is the only place that writes there — and only for /api/compose. A raise
in the logger propagates out of send_response and closes the socket
mid-response, which the browser reports as a failed fetch."""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "tools" / "lab"))

import lab_core  # noqa: E402
import serve  # noqa: E402

_COMPOSE_LINE: str = "POST /api/compose HTTP/1.1"
_POLL_LINE: str = "GET /api/job/j1 HTTP/1.1"


def _handler() -> serve.LabHandler:
    # BaseHTTPRequestHandler.__init__ needs a live socket; bypass it —
    # log_message reads no connection state on the paths under test.
    return object.__new__(serve.LabHandler)


def check_log_message_compose_survives_no_stderr() -> None:
    # The exact pythonw.exe condition: sys.stderr is None on the one
    # route this logger touches. Must not raise (old code did).
    handler: serve.LabHandler = _handler()
    saved: object = sys.stderr
    sys.stderr = None
    try:
        handler.log_message('"%s" %s %s', _COMPOSE_LINE, "200", "-")
    finally:
        sys.stderr = saved


def check_log_message_skips_non_compose() -> None:
    # Polling and static reads are noise: the logger must not even reach
    # the stderr write for them, so a None sink is irrelevant.
    handler: serve.LabHandler = _handler()
    saved: object = sys.stderr
    sys.stderr = None
    try:
        handler.log_message('"%s" %s %s', _POLL_LINE, "200", "-")
    finally:
        sys.stderr = saved


# --- system-player opens the *loaded* audition, not always a run ---------
# The endpoint feeds os.startfile, so its only guards are the name shape
# and file existence; both must reject before any open is attempted.


def check_audition_open_rejects_path_escape() -> None:
    try:
        serve._api_audition_open(name="../secret")
    except AssertionError:
        return
    raise AssertionError("non-alnum audition name must be rejected")


def check_audition_open_rejects_missing(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "AUDITIONS_DIR", tmp_path)
    try:
        serve._api_audition_open(name="deadbeef")
    except AssertionError:
        return
    raise AssertionError("missing audition .mid must be rejected")


def check_audition_open_starts_existing(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(lab_core, "AUDITIONS_DIR", tmp_path)
    (tmp_path / "abc123.mid").write_bytes(b"MThd")
    opened: dict = {}
    monkeypatch.setattr(serve.os, "startfile", lambda p: opened.update(path=p))
    result: dict = serve._api_audition_open(name="abc123")
    assert opened["path"].endswith("abc123.mid"), opened
    assert result["opened"].endswith("abc123.mid"), result
