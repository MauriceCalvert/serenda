"""The device-schedule run explaining itself: the single indented .trace tree.

Split out of device_schedule_model (M008). The tree is built from the FROZEN plan plus
the render tally, never from state the render loop kept, so explaining a run costs the
model nothing when tracing is off (S8/S13) and the explanation cannot disagree with what
was rendered. Everything structural is re-derived through device_schedule_geometry -- the
same walk, blocks and journey the seams used -- so the tree reports the piece's real
geometry rather than a second opinion about it.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FormalPlan, Note, ResolvedBrief
from composition_model.device_schedule_geometry import (
    grammar_for,
    key_journey,
    piece_total_bars,
    plan_devices,
    recipes,
    tiled_blocks,
)
from composition_model.device_schedule_break import planned_break
from composition_model.device_schedule_spine import has_journey_spine, spine_required_boundaries
from device_schedule import device_schedule_plan_tree as plan_tree
from tracer import Tracer


def voice_counts(*, notes: list[Note], voice_count: int) -> tuple[int, ...]:
    """Per-voice note counts for the trace's realise leaf (index == voice)."""
    counts = [0] * voice_count
    for n in notes:
        if 0 <= n.voice < voice_count:
            counts[n.voice] += 1
    return tuple(counts)


def emit_plan_tree(
    *, brief: ResolvedBrief, plan: FormalPlan, counts: dict[int, tuple[int, ...]],
    bar_length: Fraction, tracer: Tracer,
) -> None:
    """Build the single indented .trace tree from the frozen plan + the render tally and hand
    it to the tracer (S8/S13). Pure re-derivation of the walk/blocks/journey, as solo_bars."""
    grammar = grammar_for(schedule_type=brief.schedule_type)
    total_bars = piece_total_bars(plan=plan)
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    # The SAME tiling build_spans used: the spine's phase seams forced (they were not, so the
    # trace's blocks disagreed with the plan's on every prelude), and the break plan re-drawn
    # from the seed on those seams (A005: deterministic, so it is the plan that composed).
    blocks = tiled_blocks(
        brief=brief, total_bars=total_bars, cadence_bars=cadence_bars,
        required_boundaries=(spine_required_boundaries(brief=brief, home=brief.home_key, total_bars=total_bars)
                             if has_journey_spine(brief=brief) else frozenset()))
    journey = key_journey(blocks=blocks, home=brief.home_key, cadences=plan.cadences)
    r_eff: float = grammar.r_default if brief.schedule_r is None else brief.schedule_r
    inputs = plan_tree.TreeInputs(
        brief=brief, recipes=recipes(), total_bars=total_bars,
        n_pieces=len(grammar.members), r_effective=r_eff,
        chain=tuple(plan_devices(brief=brief)), blocks=tuple(blocks),
        figurations=tuple(plan.figurations), key_journey=tuple(journey),
        harmonic_grid=plan.harmonic_grid,
        cadence=max(plan.cadences, key=lambda c: c.bar), counts=counts,
        voice_count=plan.voice_count, bar_length=bar_length,
        break_plan=planned_break(brief=brief, total_bars=total_bars, blocks=blocks),
    )
    tracer.trace_tree(root=plan_tree.build_plan_tree(inputs=inputs))
