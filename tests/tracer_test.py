"""Tracer write-encoding regression tests.

The .trace file is human-readable diagnostic text (D003), not an
engraved artifact, so it must carry the non-ASCII characters that
appear in diagnostic messages (em-dashes, etc.) instead of crashing
the whole compose run. Guards the fix for the ascii->utf-8 write.
"""

from pathlib import Path

import tracer
from tests.genre_fixture import a_composable_genre
from tracer import TraceNode, get_tracer, reset_tracer, set_trace_enabled

# The em-dash, from its code point (L019: test source stays ASCII).
_EM_DASH: str = chr(0x2014)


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
        t.trace_decision(f"L2h Harmony: final prep collapsed {_EM_DASH} V/V kept")
        return t.write(tmp_path)

    path: Path | None = _with_tracing(body)
    assert path is not None and path.exists(), "trace file was not written"
    text: str = path.read_text(encoding="utf-8")
    assert _EM_DASH in text, "em-dash lost on round-trip; trace must be UTF-8"


def _traced(*, tree: bool) -> str:
    """One run's output: a decision line and a report line, in tree mode or flat."""
    def body() -> str:
        t = get_tracer()
        t.start(genre=a_composable_genre(), affect="Freudigkeit", key="Dm")
        if tree:
            t.trace_tree(TraceNode(label="ROOT", children=()), legend="# legend\n")
        t.trace_decision("a decision line")
        t.trace_report("Breath report (report, never gating): q=60")
        t.trace_register(["R1 a register line"])
        return t.get_output()
    return _with_tracing(body)


def check_a_report_line_reaches_a_flat_trace_before_the_register_block() -> None:
    text: str = _traced(tree=False)
    assert "a decision line" in text
    assert text.index("Breath report") < text.index("REGISTER"), text


def check_a_report_line_survives_tree_mode_where_a_decision_line_does_not() -> None:
    """The contrast is the falsifier: tree mode drops the decision line (so a report traced as a decision would be
    lost) and keeps the report line, after the FAULTS / SCORES footer and before the register block."""
    text: str = _traced(tree=True)
    assert "a decision line" not in text, text
    assert text.index("SCORES") < text.index("Breath report") < text.index("REGISTER"), text


def check_the_null_tracer_takes_a_report_line() -> None:
    assert tracer.NULL_TRACER.trace_report("Breath report") is None
