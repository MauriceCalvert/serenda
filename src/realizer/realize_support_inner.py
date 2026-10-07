"""The STRUCK SUPPORT with INNER PARTS (docs/Tier3_Design/toccata.md S6e, S6e.4): the bass struck once per harmony
slot, the inner parts as the plan wrote them (`planner.support_inner`), and the runner above them
(`realizer.support_beats`). A pure function of the plan and the grid (A005); `realizer.realize_support` routes a plan
with inner parts here and keeps its two-part path as built. The runner's windows reach the hand's range; its planning
ceiling (`tessitura_high`) is a cost, not a wall (S6f).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_support import SupportPlan

from emission.emit import RawVoices
from common.section_parts import section_parts, support_body
from realizer.line_steps import hand_range
from realizer.realize_degree import degree_in_key
from realizer.realize_ladder import degree_of_pos
from realizer.support_beats import BeatRequest
from realizer.support_beats_search import plan_beats
from realizer.support_runner import runner_onsets
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length
from tracer import NULL_TRACER, Tracer


def realize_inner_support(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                          tracer: Tracer = NULL_TRACER) -> RawVoices:
    """The runner, the inner parts and the bass of one support span with inner parts."""
    plan: SupportPlan = spec.support
    roles = section_parts(scoring=scoring)
    bar: Fraction = bar_length(metre=metre)
    start: Fraction = (spec.start_bar - 1) * bar
    hand: tuple[int, int] = hand_range(scoring=scoring, voice=roles.lead)
    ceiling: int = scoring.assignments[roles.lead].tessitura_high or hand[1]
    support: dict[int, list[tuple[Fraction, Fraction, int]]] = {
        roles.foundation: [(s.onset, s.duration, s.bass) for s in plan.strikes],
        **{line.part: list(line.notes) for line in plan.inner}}
    end: Fraction = start + spec.bars * bar
    runner = plan_beats(BeatRequest(
        plan=plan, slots=tuple(slot_at(grid=grid, onset=s.onset) for s in plan.strikes),
        following=next((s for s in grid.slots if s.start <= end < s.end), None),
        notes=tuple(runner_onsets(plan=plan, start=start, bar=bar)),
        windows=tuple(plan.window(k=k, hand=hand, ceiling=hand[1]) for k in range(len(plan.strikes))),
        soft_ceiling=ceiling,
        support=support, part=roles.lead, key=spec.from_key,
        body=support_body(scoring=scoring, parts=tuple(sorted(scoring.assignments))), metre=metre,
        beat=beat_length(metre=metre)))
    raw: RawVoices = {roles.lead: [(o, v, m, degree_of_pos(pos=q)) for o, v, m, q in runner]}
    for part, line in support.items():
        raw[part] = [(o, d, m, degree_in_key(pitch=m, local_key=slot_at(grid=grid, onset=o).local_key))
                     for o, d, m in line]
    tracer.trace_decision(
        f"L2v support bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} ({plan.draw.witness}): runner "
        f"v{roles.lead} in {plan.values[0]} over inner parts {roles.inner} (value {plan.draw.inner_value}) and bass "
        f"v{roles.foundation}; runner {min(m for _o, _v, m, _q in runner)}-{max(m for _o, _v, m, _q in runner)}")
    return raw
