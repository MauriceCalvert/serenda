"""The SECTIONAL Form's close seat (docs/Tier3_Design/toccata.md S6d.2 item 6, S6d.6), split out of
`composition_model.sectional_plan` at the M008 gate.

The final retrieved gesture is seated toward the register the plan leaves it in, read from the LAST span before the
close (S6h.3): after a struck support, the runner's last window's middle above and the support's mean bass below; after
the chordal body, each part's last pitch. It sits inside the body's FLOOR, the lowest bass any span sounded or the
sweep's planned nadir, as a `register_slice` genre's frame seats it (the register driver's close hand-over stamp; a
renderer never names the script's modules, register_wiring_test).
The cadences are re-stated through `PlanSpans.cadences`; a template final is floored by its own planner and left as it
is.
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import CadenceSpec, FigurationSpec, Scoring
from common.domain_support import SupportPlan
from planner.cadence_final_draw import FinalCadenceRequest, refloor_final
from common.section_parts import section_parts
from realizer.line_steps import hand_range
from realizer.sweep_contour import planned_band
from tracer import NULL_TRACER, Tracer


def _targets(*, last: FigurationSpec, scoring: Scoring) -> dict[int, int]:
    """Every part's target from the LAST span before the close (S6h.3): after a struck support, the runner's last
    window's middle, the support's mean bass and the inner parts' last notes (S6e.4 F1: a close of 3-4 lines reads only
    that the target names every part); after the chordal body, each part's last pitch."""
    lower: int = section_parts(scoring=scoring).foundation
    if last.chordal is not None:
        return {p: last.chordal.last(p) for p in last.chordal.lines}
    if last.sequence is not None:
        return {p: last.sequence.last(p) for p, line in last.sequence.lines.items() if line}
    plan: SupportPlan = last.support
    assert plan is not None, f"the span before the close (bar {last.start_bar}) carries no support or chordal plan"
    upper: int = last.lead_part
    hand: tuple[int, int] = hand_range(scoring=scoring, voice=upper)
    window = plan.window(k=len(plan.strikes) - 1, hand=hand, ceiling=scoring.assignments[upper].tessitura_high or hand[1])
    basses: list[int] = [s.bass for s in plan.strikes]
    return {upper: sum(window) // 2, lower: round(sum(basses) / len(basses)),
            **{line.part: line.notes[-1][2] for line in plan.inner}}


def seat_close(*, cadences: list[CadenceSpec], figurations: list[FigurationSpec], scoring: Scoring,
               request: FinalCadenceRequest | None, tracer: Tracer = NULL_TRACER) -> list[CadenceSpec]:
    """The cadences with the final retrieved gesture seated from the plan (module docstring item 6); a template
    final is floored by its own planner and left as it is."""
    final: CadenceSpec = max(cadences, key=lambda c: c.bar)
    if final.retrieved is None:
        return cadences
    last: FigurationSpec = max(figurations, key=lambda f: f.start_bar)
    target: dict[int, int] = _targets(last=last, scoring=scoring)
    # The body's floor is the lowest the body sounded: any span's lowest bass or the sweep's nadir (S6d.6: the
    # support's alone floored the close above the line and pushed its bass into the right hand).
    lower: int = section_parts(scoring=scoring).foundation
    basses: list[int] = [s.bass for f in figurations if f.support is not None for s in f.support.strikes] + [
        m for f in figurations if f.chordal is not None
        for _o, _d, m in f.chordal.lines[lower] + f.chordal.struck.get(lower, ())] + [
        m for f in figurations if f.sequence is not None for _o, _d, m in f.sequence.lines[lower]]
    sweep = next(f for f in figurations if f.sweep is not None)
    floor: int = min(basses + [planned_band(plan=sweep.sweep, scoring=scoring)[0]])
    tracer.trace_decision(f"L2s close seat: toward {target} over the support's floor {floor}")
    seated = replace(final, gather_target=target, body_floor=floor, retrieved=final.retrieved if request is None
                     else refloor_final(request=request, drawn=final.retrieved, body_floor=floor, tracer=tracer))
    return [seated if c is final else c for c in cadences]
