"""Formal-plan trace lines (the L1/L2 block of `PipelineTracer.trace_plan`).

Split from the `tracer` facade to keep the tracer modules under the M008 size
cap. This is the pure line-builder: it reads a `FormalPlan` and returns the
ordered diagnostic lines (one L1 summary, then the L2 sections sorted by bar).
The `PipelineTracer` method appends the returned lines verbatim, so the emitted
`.trace` text is byte-identical to the pre-split single-method version.
"""

from common.domain import FormalPlan


def plan_lines(*, plan: FormalPlan, tempo: int) -> list[str]:
    """Return the ordered L1/L2 plan lines: the summary, then bar-sorted sections."""
    metre_str: str = f"{int(plan.bar_length * 4)}/4"
    lines: list[str] = [
        f"L1 Plan: {plan.total_bars} bars | {len(plan.entries)} entries | "
        f"{len(plan.episodes)} episodes | {len(plan.cadences)} cadences | "
        f"{metre_str} | tempo={tempo}"
    ]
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
        lines.append(line)
    return lines
