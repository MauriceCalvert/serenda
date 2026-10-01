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

from common.domain import FormalPlan, ResolvedBrief
from common.domain_formation import Formation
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
from realizer.span_render_loop import SpanTally
from tracer import Tracer
from tracer_tree import legend


def emit_plan_tree(
    *, brief: ResolvedBrief, plan: FormalPlan, counts: dict[int, SpanTally],
    bar_length: Fraction, tracer: Tracer, formation: Formation,
) -> None:
    """Build the single indented .trace tree from the frozen plan + the render tally and hand
    it to the tracer (S8/S13). Pure re-derivation of the walk/blocks/journey; the leaves and the
    legend name the parts by *formation*'s words (nvoice_parts.md S10.6 items 37, 87). The phrase
    breaths are read off the plan (`FormalPlan.breath_plan`, stage BR): tree mode drops the flat
    `L2br` lines `stamp_spans` traced, so the tree states them."""
    assert plan.breath_plan is not None, (
        "a device-schedule plan carries its phrase-breath plan (stamp_spans plans it before fill 1); the tree has "
        "none to state")
    grammar = grammar_for(schedule_type=brief.schedule_type)
    total_bars, blocks = piece_tiling(brief=brief, plan=plan)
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
        owner_schedule=plan.owner_schedule, formation=formation, breath_plan=plan.breath_plan,
    )
    text: str = legend(labels=tuple(formation.label_of(i) for i in range(len(formation.parts))))
    tracer.trace_tree(root=plan_tree.build_plan_tree(inputs=inputs), legend=text)


def piece_tiling(*, brief: ResolvedBrief, plan: FormalPlan) -> tuple[int, list[tuple[int, int, str]]]:
    """The piece's length and the SAME tiling build_spans used, re-derived from the frozen plan: the spine's
    phase seams forced (they were not, so the trace's blocks disagreed with the plan's on every prelude). The
    break plan is re-drawn from the seed on these blocks (`planned_break`; A005: deterministic, so it is the
    plan that composed)."""
    total_bars: int = piece_total_bars(plan=plan)
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    blocks = tiled_blocks(
        brief=brief, total_bars=total_bars, cadence_bars=cadence_bars,
        required_boundaries=(spine_required_boundaries(brief=brief, home=brief.home_key, total_bars=total_bars)
                             if has_journey_spine(brief=brief) else frozenset()))
    return total_bars, blocks
