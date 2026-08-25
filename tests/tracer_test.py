"""Tracer write-encoding regression tests.

The .trace file is human-readable diagnostic text (D003), not an
engraved artifact, so it must carry the non-ASCII characters that
appear in diagnostic messages (em-dashes, etc.) instead of crashing
the whole compose run. Guards the fix for the ascii->utf-8 write.
"""

from pathlib import Path

import tracer
from tests.genre_fixture import a_composable_genre
from tracer import get_tracer, reset_tracer, set_trace_enabled


def _with_tracing(fn):
    """Run fn with tracing enabled, restoring the global flag after."""
    previous: bool = tracer.TRACE_ENABLED
    set_trace_enabled(True)
    reset_tracer()
    try:
        return fn()
    finally:
        set_trace_enabled(previous)
        reset_tracer()


def check_write_accepts_non_ascii_message(tmp_path: Path) -> None:
    """A decision line with an em-dash must write, not raise.

    Falsifiable: under encoding="ascii" this raised
    UnicodeEncodeError and aborted compose() (run-0025 repro).
    """
    def body() -> Path | None:
        t = get_tracer()
        t.start(genre=a_composable_genre(), affect="Freudigkeit", key="Dm")
        t.trace_decision("L2h Harmony: final prep collapsed — V/V kept")
        return t.write(tmp_path)

    path: Path | None = _with_tracing(body)
    assert path is not None and path.exists(), "trace file was not written"
    text: str = path.read_text(encoding="utf-8")
    assert "—" in text, "em-dash lost on round-trip; trace must be UTF-8"
