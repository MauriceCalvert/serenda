"""The SEQUENCE span realizer (docs/Tier3_Design/toccata.md S6q.2): one group's share of the body's sequence plan.
The plan (`FigurationSpec.sequence`, `planner.sequence_plan`) was made once over every link at plan time; this emits
the notes each part ATTACKS inside the span, each keyed to its slot's key (the link's). A silent part emits nothing.
A pure function of the plan and the grid (A005).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_sequence import SequencePlan
from emission.emit import RawVoices
from realizer.realize_degree import degree_in_key
from theory.grid_harmony import slot_at
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


def realize_sequence(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                     tracer: Tracer = NULL_TRACER) -> RawVoices:
    """The parts' notes attacked in bars `spec.start_bar`.. of the body's sequence plan."""
    plan: SequencePlan = spec.sequence
    assert plan is not None, f"the sequence span at bar {spec.start_bar} carries no plan"
    bar: Fraction = bar_length(metre=metre)
    start: Fraction = (spec.start_bar - 1) * bar
    raw: RawVoices = {}
    for part, line in plan.notes_in(start=start, end=start + spec.bars * bar).items():
        if not line:
            continue
        assert part in scoring.assignments, f"the sequence plan names part {part}, which the scoring does not seat"
        raw[part] = [(o, d, m, degree_in_key(pitch=m, local_key=slot_at(grid=grid, onset=o).local_key))
                     for o, d, m in line]
    first: int = spec.start_bar - plan.start_bar
    tracer.trace_decision(
        f"L2v sequence bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} ({plan.witness}, "
        f"{plan.layouts[first]}): links on {' '.join(plan.keys[first:first + spec.bars])}, "
        f"{sum(len(v) for v in raw.values())} notes")
    return raw
