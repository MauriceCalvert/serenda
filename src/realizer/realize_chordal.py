"""The CHORDAL BODY span realizer (docs/Tier3_Design/toccata.md S6h.3): one key area's share of the body's plan. The
plan (`FigurationSpec.chordal`, `planner.chordal_search`) was made once across every key area at plan time; this emits
the notes each part ATTACKS inside the span, a tied note with the span of its attack. A pure function of the plan and
the grid (A005).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_chordal import ChordalPlan
from emission.emit import RawVoices
from realizer.realize_degree import degree_in_key
from theory.grid_harmony import slot_at
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


def realize_chordal(*, spec: FigurationSpec, grid: HarmonicGrid, scoring: Scoring, metre: tuple[int, int],
                    tracer: Tracer = NULL_TRACER) -> RawVoices:
    """The parts' notes attacked in bars `spec.start_bar`.. of the body's chordal plan."""
    plan: ChordalPlan = spec.chordal
    assert plan is not None, f"the chordal span at bar {spec.start_bar} carries no plan"
    bar: Fraction = bar_length(metre=metre)
    start: Fraction = (spec.start_bar - 1) * bar
    raw: RawVoices = {}
    end: Fraction = start + spec.bars * bar
    struck = plan.struck_in(start=start, end=end)
    for part, line in plan.notes_in(start=start, end=end).items():
        assert part in scoring.assignments, f"the chordal plan names part {part}, which the scoring does not seat"
        # A part's struck notes sound with its own (the arioso's bass in octaves, S4f): two notes at one onset.
        raw[part] = [(o, d, m, degree_in_key(pitch=m, local_key=slot_at(grid=grid, onset=o).local_key))
                     for o, d, m in sorted(line + struck.get(part, ()))]
    held = [s for s in plan.suspensions if start <= s.onset < start + spec.bars * bar]
    tracer.trace_decision(
        f"L2v chordal bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in {spec.from_key} ({plan.witness}): "
        f"{sum(len(v) for v in raw.values())} notes, suspensions "
        f"{', '.join(f'v{s.part} {s.held}->{s.resolution}@{s.onset}' for s in held) or 'none'}")
    return raw
