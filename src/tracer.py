"""Pipeline tracer -- structured diagnostic lines, written to .trace (D003).

The trace must allow debugging of any pipeline decision without access
to source code or a debugger. Spec: docs/Tier4_Specs/tracer.md.

This module is the tracer facade. To stay under the M008 size cap the concrete
tracer, its `Fault` record, and the plan-line builder live in sibling modules;
they are re-exported here so external callers still import every public name
(`Tracer`, `NULL_TRACER`, `PipelineTracer`, `Fault`, `get_tracer`,
`reset_tracer`, `set_trace_enabled`) from `tracer`. The mutable on/off flag
`TRACE_ENABLED` is owned by `tracer_pipeline`; `tracer.TRACE_ENABLED` reads
forward there (PEP 562 `__getattr__`) so the flag has a single live binding.
"""

import typing

from common.domain import (
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    Note,
)
from tracer_faults import Fault  # noqa: F401  (re-exported for callers)
from tracer_pipeline import (  # noqa: F401  (re-exported for callers)
    PipelineTracer,
    set_trace_enabled,
)
from tracer_tree import TraceNode  # noqa: F401  (re-exported for callers)
import tracer_pipeline as _tracer_pipeline


class Tracer(typing.Protocol):
    """The diagnostic sink the planner and renderers write to (Phase 2 shell
    port). Injected as a parameter defaulting to the no-op `NULL_TRACER`; the
    driver wires the real `PipelineTracer` at the edge. Drawn so the pure core
    never reaches a module-global tracer (A008): tracing is a process-edge
    effect, gated by `TRACE_ENABLED`, and never reaches the engraved `.note`."""

    def trace_decision(self, line: str) -> None: ...

    def trace_tree(self, root: "TraceNode", legend: str) -> None: ...

    def trace_render_span(
        self,
        spec: "EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec",
        notes: list[Note],
        plan: FormalPlan,
    ) -> None: ...

    def trace_render_total(self, total_notes: int) -> None: ...

    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int, metre: tuple[int, int]) -> None: ...

    def trace_faults(self, faults: "list[Fault]") -> None: ...

    def trace_scores(self, scores: dict[str, float]) -> None: ...

    def trace_register(self, lines: list[str]) -> None: ...

    def trace_report(self, line: str) -> None: ...


_tracer: PipelineTracer | None = None


def get_tracer() -> PipelineTracer:
    """Return the global tracer instance, creating it if needed."""
    global _tracer
    if _tracer is None:
        _tracer = PipelineTracer()
    return _tracer


def reset_tracer() -> PipelineTracer:
    """Discard the current tracer and return a fresh one."""
    global _tracer
    _tracer = PipelineTracer()
    return _tracer


class NullTracer:
    """A no-op `Tracer`: every method does nothing. The injected default for
    the planner/renderer core so it never reaches the module-global tracer
    (Phase 2). Production wires the real `PipelineTracer` at the driver edge."""

    def trace_decision(self, line: str) -> None:
        return None

    def trace_tree(self, root: "TraceNode", legend: str) -> None:
        return None

    def trace_render_span(
        self,
        spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
        notes: list[Note],
        plan: FormalPlan,
    ) -> None:
        return None

    def trace_render_total(self, total_notes: int) -> None:
        return None

    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int, metre: tuple[int, int]) -> None:
        return None

    def trace_faults(self, faults: list[Fault]) -> None:
        return None

    def trace_scores(self, scores: dict[str, float]) -> None:
        return None

    def trace_register(self, lines: list[str]) -> None:
        return None

    def trace_report(self, line: str) -> None:
        return None


# The shared no-op tracer the core defaults to (a stateless singleton: every
# method is a no-op, so one instance is safe to share).
NULL_TRACER: NullTracer = NullTracer()


def __getattr__(name: str) -> object:
    """PEP 562 module getattr. `TRACE_ENABLED` is the runtime-mutable flag owned
    by `tracer_pipeline` (where the tracer's guards read it and `set_trace_enabled`
    rebinds it); reading it through the facade returns that one live value. Any
    other unknown name is a genuine AttributeError."""
    if name == "TRACE_ENABLED":
        return _tracer_pipeline.TRACE_ENABLED
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
