"""The concrete pipeline tracer, its global on/off flag, and the flag setter.

Split from the `tracer` facade to keep every tracer module under the M008 size
cap. `TRACE_ENABLED`, `set_trace_enabled`, and `PipelineTracer` live together
because the tracer's guards read the bare `TRACE_ENABLED` global and the setter
rebinds it: co-locating them keeps that read/write pair intact. The `tracer`
facade re-exports `PipelineTracer` and `set_trace_enabled`, and forwards
`tracer.TRACE_ENABLED` reads here (PEP 562), so external callers are unchanged.
"""

import logging
from pathlib import Path

from common.domain import (
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    Note,
)
from tracer_faults import Fault, format_fault
from tracer_plan_lines import plan_lines
from tracer_tree import TraceNode, TraceTreeSink, register_footer

_logger: logging.Logger = logging.getLogger(__name__)

TRACE_ENABLED: bool = False


class PipelineTracer:
    def __init__(self) -> None:
        self._lines: list[str] = []
        self._name: str = "trace"
        self._output_dir: Path | None = None
        # Tree mode (device_schedule): a model hands over a whole indented tree; the sink also
        # collects the faults/scores for the footer (S8.4). A fresh tracer per run (reset_tracer),
        # so no reset in start() is needed.
        self._tree: TraceTreeSink | None = None
        # The register-authority S1 table (register_authority_specs.md S4.6). A SEPARATE
        # persistent buffer so it survives BOTH modes: tree mode discards `_lines` at serialise --
        # keeping the register block here (never in `_lines`) makes it order-independent of when
        # the device model hands over its tree.
        self._register_lines: list[str] = []

    def start(
        self,
        genre: str,
        affect: str,
        key: str,
        tempo: int = 0,
        output_dir: Path | None = None,
        trace_name: str | None = None,
    ) -> None:
        if not TRACE_ENABLED:
            return
        self._lines = []
        self._name = trace_name if trace_name is not None else f"{genre}_{key}"
        self._output_dir = output_dir
        self._lines.append(f"=== {genre} / {affect} / {key} / {tempo} bpm ===")

    def trace_plan(
        self,
        plan: FormalPlan,
        affect: str,
        tempo: int,
        metre: tuple[int, int],
    ) -> None:
        if not TRACE_ENABLED:
            return
        self._lines.extend(plan_lines(plan=plan, tempo=tempo, metre=metre))

    def trace_decision(self, line: str) -> None:
        """Free-form per-decision line (D003: per-bar decision log)."""
        if not TRACE_ENABLED:
            return
        self._lines.append(line)

    def trace_register(self, lines: list[str]) -> None:
        """The register-authority table, accumulated in a persistent buffer so it survives tree
        mode (get_output emits it in both modes, register_authority_specs.md S4.6)."""
        if TRACE_ENABLED: self._register_lines.extend(lines)   # noqa: E701 (M008 footprint)

    def trace_tree(self, root: TraceNode, legend: str) -> None:
        """Open tree mode with a whole indented trace tree (device_schedule VM, S8) under its *legend*
        (`tracer_tree.legend`, from the piece's formation). When present it REPLACES the flat line dump
        at serialise time; the sink also collects the faults/scores (reported by the gate after render)
        for the footer."""
        if not TRACE_ENABLED: return   # noqa: E701  (one-line guard: M008 footprint)
        self._tree = TraceTreeSink(root, legend)

    def trace_render_span(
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
        if self._tree is not None: self._tree.set_faults(faults=faults)  # noqa: E701
        self._lines.append(
            f"Faults: {errors} error(s), {warnings} warning(s) "
            f"(criterion 2 counts errors; D012 tiers)"
        )
        for f in faults:
            self._lines.append(f"  {format_fault(f)}")

    def trace_scores(self, scores: dict[str, float]) -> None:
        """Evaluation scorer dashboard block (v1_plan ruling 7)."""
        if not TRACE_ENABLED:
            return
        if self._tree is not None: self._tree.set_scores(scores)   # tree-mode SCORES footer (S8.4)  # noqa: E701
        self._lines.append("Scores:")
        for name, value in scores.items():
            self._lines.append(f"  {name}: {value:.4f}")

    def get_output(self) -> str:
        # Tree mode (a model handed over a whole tree) renders legend + tree + faults/scores footer
        # via the sink; every other model keeps the flat lines (S8.4). The register table appends in
        # BOTH modes (S1 S4.6), via tracer_tree.register_footer to keep this module at its M008 cap.
        return (self._tree.render() if self._tree is not None
                else "\n".join(self._lines) + ("\n" if self._lines else "")) \
            + register_footer(self._register_lines)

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


def set_trace_enabled(enabled: bool) -> None:
    """Turn tracing on or off globally."""
    global TRACE_ENABLED
    TRACE_ENABLED = enabled
