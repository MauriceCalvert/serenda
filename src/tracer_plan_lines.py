"""Formal-plan trace lines (the L1/L2 block of `PipelineTracer.trace_plan`).

Split from the `tracer` facade to keep the tracer modules under the M008 size
cap. This is the pure line-builder: it reads a `FormalPlan` and returns the
ordered diagnostic lines (one L1 summary, then the L2 spans sorted by bar).
The `PipelineTracer` method appends the returned lines verbatim, so the emitted
`.trace` text is byte-identical to the pre-split single-method version. The
rendered-span line of `PipelineTracer.trace_render_span` (`render_span_line`, the
L3 lines) lives here too, moved verbatim to keep `tracer_pipeline` under its cap.
"""

from common.domain import CadenceSpec, EntrySpec, EpisodeSpec, FigurationSpec, FormalPlan, Note


def plan_lines(*, plan: FormalPlan, tempo: int, metre: tuple[int, int]) -> list[str]:
    """Return the ordered L1/L2 plan lines: the summary, then bar-sorted spans. *metre* is the brief's own, printed as
    it is (a bar length cannot name it: 6/8 and 3/4 share one)."""
    metre_str: str = f"{metre[0]}/{metre[1]}"
    lines: list[str] = [
        f"L1 Plan: {plan.total_bars} bars ({plan.body_bars} body + "
        f"{plan.total_bars - plan.body_bars} close) | {len(plan.entries)} entries | "
        f"{len(plan.episodes)} episodes | {len(plan.cadences)} cadences | "
        f"{metre_str} | tempo={tempo}"
    ]
    spans: list[tuple[int, str]] = []
    for e in plan.entries:
        spans.append((
            e.bar,
            f"L2 Entry   bar {e.bar} {e.local_key} {e.treatment} "
            f"voice={e.lead_voice} cause={e.cause or '-'}",
        ))
    for ep in plan.episodes:
        # The planned BAND, beside the span. It is the one register bound the episode planner
        # produces -- `render_grids_register` and `render_seams` seat into it, and it is the
        # certified arpeggio's fallback where a voice touches neither seam -- and until now it
        # was written nowhere a reader could hold it against the notes, which is half of why
        # #0518 went unmeasured.
        band: str = " ".join(
            f"v{v}=({lo},{hi})" for v, (lo, hi) in sorted(ep.register.items()))
        spans.append((
            ep.start_bar,
            f"L2 Episode bars {ep.start_bar}-{ep.start_bar + ep.bars - 1} "
            f"{ep.from_key} -> {ep.to_key} device={ep.device or '-'} band {band}"
            # A same-key sequence panel's per-unit step and the roots that follow it (W6 3.1).
            + (f" sequence step={ep.sequence_step:+d} roots={''.join(map(str, ep.harmonic_progression))}"
               if ep.sequence_step else ""),
        ))
    for c in plan.cadences:
        prov: str = ""
        if c.slot is not None:
            tells: str = "+".join(c.tells) if c.tells else "-"
            # The FIGURE the spec carries, beside the tells. The tell string is a policy
            # KEY (data/cadences/policy.yaml gates realisation on `suspension-4-3`), so it
            # stays fixed even when the sounded interval is a 7-6 or a 9-8 -- printing the
            # figure is what tells the reader which interval the ear actually gets.
            figure: str = "" if c.suspension is None else f" susp={c.suspension}"
            prov = f" [{c.slot} s{c.strength} {c.template} tells={tells}{figure}]"
        spans.append((
            c.bar - c.bars + 1,
            f"L2 Cadence bar {c.bar} {c.local_key} {c.cadence_type}{prov}",
        ))
    for _, line in sorted(spans, key=lambda t: t[0]):
        lines.append(line)
    return lines


def render_span_line(
    *, spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec, notes: list[Note], voice_count: int,
) -> str:
    """The L3 line of one rendered span: its kind and bars, then the note count per voice."""
    counts: dict[int, int] = {}
    for n in notes:
        counts[n.voice] = counts.get(n.voice, 0) + 1
    per_voice: str = " | ".join(f"{counts.get(v, 0)} notes v{v}" for v in range(voice_count))
    if isinstance(spec, EntrySpec):
        return f"L3 Entry   bar {spec.bar} -> {per_voice}"
    if isinstance(spec, EpisodeSpec):
        return f"L3 Episode bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} -> {per_voice}"
    if isinstance(spec, FigurationSpec):
        return f"L3 Figuration bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} -> {per_voice}"
    return f"L3 Cadence bar {spec.bar} -> {per_voice}"
