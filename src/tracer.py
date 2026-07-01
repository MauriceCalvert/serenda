"""Pipeline tracer -- structured diagnostic lines, written to .trace (D003).

The trace must allow debugging of any pipeline decision without access
to source code or a debugger. Spec: docs/Tier4_Specs/tracer.md.
"""

import logging
import typing
from dataclasses import dataclass
from pathlib import Path

from common.domain import (
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    Note,
)

_logger: logging.Logger = logging.getLogger(__name__)

TRACE_ENABLED: bool = False


class Tracer(typing.Protocol):
    """The diagnostic sink the planner and renderers write to (Phase 2 shell
    port). Injected as a parameter defaulting to the no-op `NULL_TRACER`; the
    driver wires the real `PipelineTracer` at the edge. Drawn so the pure core
    never reaches a module-global tracer (A008): tracing is a process-edge
    effect, gated by `TRACE_ENABLED`, and never reaches the engraved `.note`."""

    def trace_decision(self, line: str) -> None: ...

    def trace_render_section(
        self,
        spec: "EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec",
        notes: list[Note],
        plan: FormalPlan,
    ) -> None: ...

    def trace_render_total(self, total_notes: int) -> None: ...

    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int) -> None: ...

    def trace_faults(self, faults: "list[Fault]") -> None: ...

    def trace_scores(self, scores: dict[str, float]) -> None: ...


@dataclass(frozen=True)
class Fault:
    """Diagnostic fault record (not a domain type)."""
    bar:      int    # 1-based bar number
    beat:     float  # beat within bar, 1-based
    category: str    # e.g. "parallel_perfect", "unprepared_dissonance"
    message:  str
    severity: str = "error"  # D012 tier (v1_3_plan item 10)

    @property
    def bar_beat(self) -> str:
        return f"{self.bar}.{self.beat:.0f}"


class PipelineTracer:
    def __init__(self) -> None:
        self._lines: list[str] = []
        self._name: str = "trace"
        self._output_dir: Path | None = None

    def start(
        self,
        genre: str,
        affect: str,
        key: str,
        output_dir: Path | None = None,
        trace_name: str | None = None,
    ) -> None:
        if not TRACE_ENABLED:
            return
        self._lines = []
        self._name = trace_name if trace_name is not None else f"{genre}_{key}"
        self._output_dir = output_dir
        self._lines.append(f"=== {genre} / {affect} / {key} ===")

    def trace_plan(
        self,
        plan: FormalPlan,
        affect: str,
        tempo: int,
    ) -> None:
        if not TRACE_ENABLED:
            return
        metre_str: str = f"{int(plan.bar_length * 4)}/4"
        self._lines.append(
            f"L1 Plan: {plan.total_bars} bars | {len(plan.entries)} entries | "
            f"{len(plan.episodes)} episodes | {len(plan.cadences)} cadences | "
            f"{metre_str} | tempo={tempo}"
        )
        sections: list[tuple[int, str]] = []
        for e in plan.entries:
            sections.append((
                e.bar,
                f"L2 Entry   bar {e.bar} {e.local_key} {e.treatment} "
                f"voice={e.lead_voice}",
            ))
        for ep in plan.episodes:
            sections.append((
                ep.start_bar,
                f"L2 Episode bars {ep.start_bar}-{ep.start_bar + ep.bars - 1} "
                f"{ep.from_key} -> {ep.to_key}",
            ))
        for c in plan.cadences:
            prov: str = ""
            if c.slot is not None:
                tells: str = "+".join(c.tells) if c.tells else "-"
                prov = f" [{c.slot} s{c.strength} {c.template} tells={tells}]"
            sections.append((
                c.bar - c.bars + 1,
                f"L2 Cadence bar {c.bar} {c.local_key} {c.cadence_type}{prov}",
            ))
        for _, line in sorted(sections, key=lambda t: t[0]):
            self._lines.append(line)

    def trace_decision(self, line: str) -> None:
        """Free-form per-decision line (D003: per-bar decision log)."""
        if not TRACE_ENABLED:
            return
        self._lines.append(line)

    def trace_render_section(
        self,
        spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
        notes: list[Note],
        plan: FormalPlan,
    ) -> None:
        if not TRACE_ENABLED:
            return
        counts: dict[int, int] = {}
        for n in notes:
            counts[n.voice] = counts.get(n.voice, 0) + 1
        per_voice: str = " | ".join(
            f"{counts.get(v, 0)} notes v{v}" for v in range(plan.voice_count)
        )
        if isinstance(spec, EntrySpec):
            self._lines.append(f"L3 Entry   bar {spec.bar} -> {per_voice}")
        elif isinstance(spec, EpisodeSpec):
            self._lines.append(
                f"L3 Episode bars {spec.start_bar}-"
                f"{spec.start_bar + spec.bars - 1} -> {per_voice}"
            )
        elif isinstance(spec, FigurationSpec):
            self._lines.append(
                f"L3 Figuration bars {spec.start_bar}-"
                f"{spec.start_bar + spec.bars - 1} -> {per_voice}"
            )
        else:
            self._lines.append(f"L3 Cadence bar {spec.bar} -> {per_voice}")

    def trace_render_total(self, total_notes: int) -> None:
        if not TRACE_ENABLED:
            return
        self._lines.append(f"L3 Total: {total_notes} notes")

    def trace_faults(self, faults: list[Fault]) -> None:
        if not TRACE_ENABLED:
            return
        errors: int = sum(1 for f in faults if f.severity == "error")
        warnings: int = len(faults) - errors
        self._lines.append(
            f"Faults: {errors} error(s), {warnings} warning(s) "
            f"(criterion 2 counts errors; D012 tiers)"
        )
        for f in faults:
            self._lines.append(
                f"  {f.bar_beat}: [{f.severity}] {f.category} -- {f.message}"
            )

    def trace_scores(self, scores: dict[str, float]) -> None:
        """Evaluation scorer dashboard block (v1_plan ruling 7)."""
        if not TRACE_ENABLED:
            return
        self._lines.append("Scores:")
        for name, value in scores.items():
            self._lines.append(f"  {name}: {value:.4f}")

    def get_output(self) -> str:
        return "\n".join(self._lines) + ("\n" if self._lines else "")

    def write(self, output_dir: Path | None = None) -> Path | None:
        if not TRACE_ENABLED:
            return None
        target_dir: Path | None = output_dir if output_dir is not None else self._output_dir
        if target_dir is None:
            return None
        target_dir.mkdir(parents=True, exist_ok=True)
        path: Path = target_dir / f"{self._name}.trace"
        path.write_text(self.get_output(), encoding="utf-8")
        _logger.info("trace written: %s", path)
        return path

    def clear(self) -> None:
        self._lines = []


_tracer: PipelineTracer | None = None


def set_trace_enabled(enabled: bool) -> None:
    """Turn tracing on or off globally."""
    global TRACE_ENABLED
    TRACE_ENABLED = enabled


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

    def trace_render_section(
        self,
        spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
        notes: list[Note],
        plan: FormalPlan,
    ) -> None:
        return None

    def trace_render_total(self, total_notes: int) -> None:
        return None

    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int) -> None:
        return None

    def trace_faults(self, faults: list[Fault]) -> None:
        return None

    def trace_scores(self, scores: dict[str, float]) -> None:
        return None


# The shared no-op tracer the core defaults to (a stateless singleton: every
# method is a no-op, so one instance is safe to share).
NULL_TRACER: NullTracer = NullTracer()
