"""A `Tracer` that HOLDS what it is told and replays it, in order, into another tracer.

A woven piece plans every subject its plan walk ranks through on its own (his R17, 2026-10-05: a subject's
pair-derived plan facts are its own; `driver_weave.plannable`). Each plan is built against one of these, and only the
plan of the subject taken -- planned and certified -- is replayed into the piece's trace, so the trace states one plan,
the one that sounded, and a refused subject's plan leaves no line. Every method of the `Tracer` protocol records its call; `replay` re-issues them.
"""
from common.domain import CadenceSpec, EntrySpec, EpisodeSpec, FigurationSpec, FormalPlan, Note
from tracer import Fault, TraceNode, Tracer


class RecordingTracer:
    """Records every `Tracer` call (method name and arguments); `replay` issues them, in order, into another."""

    def __init__(self) -> None:
        self._calls: list[tuple[str, tuple[object, ...]]] = []

    def trace_decision(self, line: str) -> None:
        self._calls.append(("trace_decision", (line,)))

    def trace_tree(self, root: TraceNode, legend: str) -> None:
        self._calls.append(("trace_tree", (root, legend)))

    def trace_render_span(
        self, spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec, notes: list[Note], plan: FormalPlan,
    ) -> None:
        self._calls.append(("trace_render_span", (spec, list(notes), plan)))

    def trace_render_total(self, total_notes: int) -> None:
        self._calls.append(("trace_render_total", (total_notes,)))

    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int, metre: tuple[int, int]) -> None:
        self._calls.append(("trace_plan", (plan, affect, tempo, metre)))

    def trace_faults(self, faults: list[Fault]) -> None:
        self._calls.append(("trace_faults", (list(faults),)))

    def trace_scores(self, scores: dict[str, float]) -> None:
        self._calls.append(("trace_scores", (dict(scores),)))

    def trace_register(self, lines: list[str]) -> None:
        self._calls.append(("trace_register", (list(lines),)))

    def trace_report(self, line: str) -> None:
        self._calls.append(("trace_report", (line,)))

    def replay(self, into: Tracer) -> None:
        """Issue every recorded call into *into*, in the order it was recorded."""
        for name, args in self._calls:
            getattr(into, name)(*args)
