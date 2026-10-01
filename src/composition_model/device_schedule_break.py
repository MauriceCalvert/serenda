"""The BREAK PLAN of a device-schedule body: the drawn form events, and the climax panel planned
UNDER them (prelude_break_plan.md S5.3 A2/A3/A4/A5).

Held apart from `device_schedule_model` (at the M008 cap) as `device_schedule_spine` and
`device_schedule_climax` are: the model's `build_spans` calls ONE function here in place of the
old climax call (through `device_schedule_sounding_roots.plan_body_roots`, BEFORE the body walk since
#0527), and reads the plan's migration and seam off the returned object. A schedule_type
that ships no break grammar (data/mined/<schedule_type>/break_grammar.yaml) keeps the far-point
climax default and an empty plan -- byte-identical, the `has_journey_spine` pattern.

What the plan changes (operator decision 6, revised 2026-09-25): the universal far-point diminution
is retired, and a drawn SWELL places the climax panel -- its place, width and fifths motion -- at the
eligible block nearest the swell's mined crest, but NEVER diminishes it (prelude_break_plan.md A3
REVISED: Bach's swells hold the running note value; the swell's own density event, a second voice
running a figure of its own, is not built, and the trace says so). A migration hands the figure to
the bass for its run inside the swap ground (device_isa) -- on a contract that admits one
(`admits_migration`); under the fixed division the draw drops it and the plan keeps it on `dropped`
(ruled 2026-09-28). A seam lifts the moving peer to the figure's onset cap over the last bars of the
body (peer_rhythm_source). Every drawn event is traced, kept or dropped, realised or not (D003): the
`L2b` line ends with `dropped_clause`, as the tree's BREAK node does.
"""
from __future__ import annotations
from common.constants import MINED_DIR

import dataclasses
from pathlib import Path

from common.domain import GestureCell, ResolvedBrief
from composition_model.device_schedule_climax import plan_and_sustain_climax, sustain_climax
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_seat import merged_grounds
from planner.break_grammar_vocabulary import load_break_grammar
from planner.break_plan import (
    NO_BREAK_PLAN, BreakPlan, PlannedEvent, draw_break_plan, dropped_clause, snap_to_seam, swell_block,
)
from planner.cell_transforms import can_diminish
from tracer import NULL_TRACER, Tracer

_MINED_ROOT: Path = MINED_DIR
_GRAMMAR_NAME: str = "break_grammar.yaml"


def break_grammar_path(*, schedule_type: str) -> "Path | None":
    """The mined break grammar for a schedule_type, or None if the slice ships none."""
    path = _MINED_ROOT / schedule_type / _GRAMMAR_NAME
    return path if schedule_type and path.is_file() else None


def _in_swap_ground(*, blocks: list[tuple[int, int, str]], bar: int) -> bool:
    return any(start <= bar < start + bars and recipes().device(dev).swap_period_bars is not None
               for start, bars, dev in blocks)


def _place_migration(*, plan: BreakPlan, blocks: list[tuple[int, int, str]]) -> BreakPlan:
    """The migration re-snapped INTO its carrier: the figure can sink into the bass only where the
    hands trade (a swap ground), so its crest goes to the nearest seam of a swap block that leaves
    room for its run before that ground ends. The mined crest (first half of the span) usually
    already sits there; a crest past the ground snaps back to its last seam with room. No swap
    ground at all: the event stays where it was drawn, unrealised, and the leaves show no run. Only the
    KEPT migration is placed; the plan's dropped events ride through unchanged (D003)."""
    migration = plan.event("migration")
    if migration is None:
        return plan
    # The grounds are the MERGED same-device swap blocks (the spine's seams split one ground into
    # several); a seam is a legal first bar when the run fits before its ground ends.
    grounds = merged_grounds(blocks=blocks, skip=frozenset())
    room = frozenset(s for s, _b, _dev in blocks for g_start, g_bars in grounds
                     if g_start <= s <= g_start + g_bars - migration.run)
    if not room:
        return plan
    placed = PlannedEvent(kind="migration", bar=snap_to_seam(bar=migration.bar, seams=room),
                          run=migration.run)
    return dataclasses.replace(plan, events=tuple(placed if e.kind == "migration" else e for e in plan.events))


def planned_break(
    *, brief: ResolvedBrief, total_bars: int, blocks: list[tuple[int, int, str]],
) -> BreakPlan:
    """The piece's break plan: drawn from the schedule_type's grammar (empty when it ships none)
    and its migration placed in a swap ground. Pure in the seed and the blocks (A005), so the trace
    re-derives exactly the plan build_spans composed under."""
    path = break_grammar_path(schedule_type=brief.schedule_type)
    if path is None:
        return NO_BREAK_PLAN
    plan = draw_break_plan(
        grammar=load_break_grammar(path), seed=brief.seed, contract=brief.contract,
        total_bars=total_bars, seams=frozenset(start for start, _bars, _dev in blocks))
    return _place_migration(plan=plan, blocks=blocks)


def plan_break(
    *, blocks: list[tuple[int, int, str]], probe: GestureCell, key_journey: list[tuple[int, str]],
    home: str, total_bars: int, brief: ResolvedBrief, tracer: Tracer = NULL_TRACER,
) -> tuple[list[tuple[int, int, str]], "int | None", "int | None", BreakPlan]:
    """Draw the break plan, then place the climax under it. Returns what plan_and_sustain_climax
    returns plus the plan. It reads no root: it runs BEFORE the body walk, so the walk plans against the
    final tiling (#0527), and the panel's harmony is `sequence_climax_panel`'s, after the walk."""
    plan: BreakPlan = planned_break(brief=brief, total_bars=total_bars, blocks=blocks)
    if plan is NO_BREAK_PLAN:
        return (*plan_and_sustain_climax(
            blocks=blocks, probe=probe, key_journey=key_journey, home=home,
            total_bars=total_bars), NO_BREAK_PLAN)
    swell = plan.event("swell")
    climax: "int | None" = (
        swell_block(blocks=blocks, crest_bar=swell.bar, total_bars=total_bars)
        if swell is not None and can_diminish(cell=probe) else None)
    migration = plan.event("migration")
    tracer.trace_decision(
        f"L2b Break plan from {plan.member or 'no member'}: "
        + (", ".join(f"{e.kind}@b{e.bar} x{e.run}" for e in plan.events) or "flat")
        + (f"; swell -> block {climax} (panel only, no diminution)" if swell is not None else "")
        + (" (swell: no eligible block, not realised)" if swell is not None and climax is None else "")
        + ("" if migration is None or _in_swap_ground(blocks=blocks, bar=migration.bar)
           else " (migration: no swap ground at its bar, not realised)")
        + dropped_clause(plan=plan, contract=brief.contract))
    blocks, climax, liquidation = sustain_climax(
        blocks=blocks, probe=probe, key_journey=key_journey, climax=climax)
    return blocks, climax, liquidation, plan


def seam_bars(*, plan: BreakPlan, blocks: list[tuple[int, int, str]]) -> frozenset[int]:
    """The bars the drawn SEAM lifts the peer over: the last `run` bars of the body (the seam is
    the terminal event by definition -- the mine measures it in the last body window)."""
    seam = plan.event("seam")
    if seam is None or not blocks:
        return frozenset()
    end: int = blocks[-1][0] + blocks[-1][1] - 1
    return frozenset(range(max(blocks[0][0], end - seam.run + 1), end + 1))
