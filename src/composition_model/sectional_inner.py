"""The sectional plan's INNER PARTS (docs/Tier3_Design/toccata.md S6e.4): the support plan given its inner parts, planned
over the span's grid around the formation's drawn homes (`planner.support_inner_search`). Split out of
`composition_model.sectional_plan` at the M008 gate.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, ResolvedBrief, Scoring
from common.domain_support import SupportPlan
from planner.part_home_draw import draw_part_homes
from common.section_parts import SectionParts, support_body
from planner.support_inner import InnerRequest
from planner.support_inner_search import plan_inner
from realizer.support_beats import heads_per_strike
from realizer.support_runner import runner_onsets
from theory.grid_harmony import slot_at
from theory.metre import beat_length
from tracer import NULL_TRACER, Tracer


def with_inner(*, plan: SupportPlan, roles: SectionParts, grid: HarmonicGrid, brief: ResolvedBrief, scoring: Scoring,
               end: Fraction, bar: Fraction, key: str, before: tuple[int, ...] | None = None,
               context: dict[int, list[tuple[Fraction, Fraction, int]]] | None = None,
               tracer: Tracer = NULL_TRACER) -> SupportPlan:
    """*plan* with its inner parts planned (`planner.support_inner`) in its span's *key*; *plan* itself where the piece
    has none. *before* and *context* are the seam's (`InnerRequest`): a span after another starts from its parts. The
    hands reserve ONE runner note, at its floor, its ROOM (its row's median gap above the alto, S6h.6) or the triad
    tone its heads need, whichever is highest (toccata_implement.md S4n, S4n.1)."""
    if not roles.inner:
        return plan
    homes: dict[int, int] = {h.part: h.centre for h in draw_part_homes(scoring=scoring, seed=brief.seed).homes}
    assert all(p in homes for p in roles.inner), (
        f"the inner parts {roles.inner} need drawn homes, got {sorted(homes)}: the formation draws them")
    following = next((s for s in grid.slots if s.start <= end < s.end), None)
    inner = plan_inner(InnerRequest(
        strikes=plan.strikes, slots=tuple(slot_at(grid=grid, onset=s.onset) for s in plan.strikes),
        following=following, parts=roles.inner, homes=tuple(homes[p] for p in roles.inner),
        bass_part=roles.foundation, value=plan.draw.inner_value, runner_gap=plan.draw.runner_gap_min, bar=bar,
        key=key, before=before, context=context or {}, runner_room=plan.draw.runner_gap_median,
        runner_heads=heads_per_strike(plan=plan, beat=beat_length(metre=brief.metre), notes=tuple(
            runner_onsets(plan=plan, start=plan.strikes[0].onset, bar=bar))),
        body=support_body(scoring=scoring, parts=roles.inner + (roles.foundation,)), metre=tuple(brief.metre),
        witness=plan.draw.witness))
    for line in inner:
        tracer.trace_decision(f"L2s inner part v{line.part} ({plan.draw.witness}, home {homes[line.part]}): "
                              f"{' '.join(str(p) for _o, _d, p in line.notes)}")
    return replace(plan, inner=inner)
