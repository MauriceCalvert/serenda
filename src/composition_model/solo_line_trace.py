"""The solo line's figuration spans, stated in the trace.

`L1 Spans` names each span the walk's grid was built from (`solo_line_plan.plan_spans`): its bars, 1-based, its
key and its phase. The weave's plan, bass, top and line trace lines left with it
(`docs/Tier3_Design/cello_prelude_passage.md` S5.5); the passage engine states its frame in its own lines
(`solo_line_frame_trace`).
"""
from __future__ import annotations


def spans_line(*, spans: tuple[tuple[int, int, str, str], ...]) -> str:
    """The `L1 Spans` line: each figuration span's bars, key and phase."""
    return "L1 Spans: " + " | ".join(
        f"{_bars(first, last)} {key} {phase}" for first, last, key, phase in spans)


def _bars(first: int, last: int) -> str:
    return str(first) if first == last else f"{first}-{last}"
