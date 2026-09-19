"""Formal-plan trace lines (the L1/L2 block of `PipelineTracer.trace_plan`).

Split from the `tracer` facade to keep the tracer modules under the M008 size
cap. This is the pure line-builder: it reads a `FormalPlan` and returns the
ordered diagnostic lines (one L1 summary, then the L2 spans sorted by bar).
The `PipelineTracer` method appends the returned lines verbatim, so the emitted
`.trace` text is byte-identical to the pre-split single-method version.
"""

from common.domain import FormalPlan


def plan_lines(*, plan: FormalPlan, tempo: int) -> list[str]:
    """Return the ordered L1/L2 plan lines: the summary, then bar-sorted spans."""
    metre_str: str = f"{int(plan.bar_length * 4)}/4"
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
        spans.append((
            ep.start_bar,
            f"L2 Episode bars {ep.start_bar}-{ep.start_bar + ep.bars - 1} "
            f"{ep.from_key} -> {ep.to_key} device={ep.device or '-'}",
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
