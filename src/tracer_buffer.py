"""A RECORDING tracer: every `Tracer` call kept in order, to be replayed onto a real tracer later.

The plan-time episode stage (`planner.episode_cascades`, M3a, output/nvoice_parts/m3/design.md S3.5) renders the
stamps and realises every episode before the compose's body render traces anything. Their trace lines must still
reach the `.trace` at the place today's render order puts them, so the stage renders under a recording: an
episode's lines ride its plan door and the emitter writes them in time order, and a refusal replays every
recording onto the compose's tracer before it re-raises, so a refused `.trace` keeps its history (#0377, D003).
"""
from __future__ import annotations

from dataclasses import dataclass

DECISION: str = "trace_decision"


@dataclass(frozen=True)
class TracedCall:
    method: str
    args: tuple[object, ...]
    kwargs: tuple[tuple[str, object], ...]


class TraceRecording:
    """Records every `Tracer` method call, in order; `replay` re-issues them onto another tracer. A stateful
    SINK, like the tracers it stands in for, so a plain class rather than a frozen record."""

    def __init__(self) -> None:
        self.calls: list[TracedCall] = []

    def _record(self, method: str, args: tuple[object, ...], kwargs: dict[str, object]) -> None:
        self.calls.append(TracedCall(method=method, args=args, kwargs=tuple(kwargs.items())))

    def trace_decision(self, *args: object, **kwargs: object) -> None:
        self._record("trace_decision", args, kwargs)

    def trace_tree(self, *args: object, **kwargs: object) -> None:
        self._record("trace_tree", args, kwargs)

    def trace_render_span(self, *args: object, **kwargs: object) -> None:
        self._record("trace_render_span", args, kwargs)

    def trace_render_total(self, *args: object, **kwargs: object) -> None:
        self._record("trace_render_total", args, kwargs)

    def trace_plan(self, *args: object, **kwargs: object) -> None:
        self._record("trace_plan", args, kwargs)

    def trace_faults(self, *args: object, **kwargs: object) -> None:
        self._record("trace_faults", args, kwargs)

    def trace_scores(self, *args: object, **kwargs: object) -> None:
        self._record("trace_scores", args, kwargs)

    def trace_register(self, *args: object, **kwargs: object) -> None:
        self._record("trace_register", args, kwargs)

    def replay(self, onto: object) -> None:
        """Re-issue every recorded call onto *onto*, in the order recorded."""
        for call in self.calls:
            getattr(onto, call.method)(*call.args, **dict(call.kwargs))

    def decision_lines(self) -> tuple[str, ...]:
        """The recorded `trace_decision` lines, asserting the recording holds nothing else: an episode's render
        traces only decisions (its 14 sites, all in `src/episode`), so a span or a tree here is a new site the
        door cannot carry -- give it a field, never drop it."""
        others = sorted({c.method for c in self.calls if c.method != DECISION})
        assert not others, (
            f"a recording expected to hold only trace_decision lines also holds {others}: the episode door carries "
            f"decision lines only (planner.episode_cascades)")
        lines: list[str] = []
        for c in self.calls:
            (line,) = c.args if c.args else (dict(c.kwargs)["line"],)
            assert isinstance(line, str), f"trace_decision recorded a {type(line).__name__}, not a line"
            lines.append(line)
        return tuple(lines)
