"""The device-schedule body's roots AS THEY SOUND, planned before the walk draws (#0527).

Three passes after the walk fix what some body bars sound whatever the walk drew there: the final
dominant prep (`harmonic_planner_dominant`: the last two bars sound V/V then V), the elided seam pivot
(`harmonic_planner_seam`: a voiced seam's last outgoing bar sounds V of the incoming key, the outgoing
supertonic) and the pre-cadence gather (`device_schedule_gather_harmony`: V7 on every bar but the last,
the tonic on the last). The walk planned against none of them, and 32 barlines in 25 of 59 pieces
sounded one root twice outside the gather's authored hold (prelude_break_plan.md S5.3, the #0527 note).

So `fixed_body_roots` states each of those bars as a `FixedRoot` through the SAME predicate its pass
fires on -- `takes_dominant_prep`, `voices_seam` (with `device_family`, the outgoing bar's texture),
`gather_block_range` -- and the walk plans every other bar against them. The final prep's V/V carries
the final approach law (`fixed_roots.final_approach`). Where neither prep nor gather sounds the tail,
the body's terminal contract (5, 1) is stated the same way, so the phrase plan conditions the closes
before it on it too. A gather ending takes no prep: the gather authors its own approach (the bars go to
the grid as `authored`).

`plan_body_roots` is the prefix of `DeviceScheduleModel.build_spans` that settles the tiling and walks
the body -- one function, so build_spans and the N-voice census (tools/research/nvoice_plan_blocks.py) cannot
walk two different bodies (A007/L017).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from common.domain import CadenceSpec, GestureCell, ResolvedBrief
from composition_model.device_schedule_break import plan_break, realise_break
from composition_model.device_schedule_climax import sequence_climax_panel
from composition_model.device_schedule_gather import gather_block_range
from composition_model.device_schedule_geometry import recipes
from device_schedule.device_schedule_device_isa import device_family
from planner.break_plan import BreakPlan
from planner.fixed_roots import FixedRoot, final_approach
from planner.harmonic_grammar import OPEN_CLOSE, TONIC_CLOSE
from planner.harmonic_planner_dominant import takes_dominant_prep
from planner.harmonic_planner_seam import voices_seam
from planner.key_planner import key_at_bar
from planner.phrase_plan import Phrase, plan_phrased_body
from rng import RngSource
from tracer import NULL_TRACER, Tracer

_V_OF_V, _DOMINANT, _TONIC = 2, 5, 1
_PIVOT_ROOT: int = 2        # V of the incoming key, a fifth up: the OUTGOING key's supertonic


@dataclass(frozen=True)
class BodyRoots:
    """The settled tiling and the walked body: *roots* one degree per body bar (in its bar's key),
    *fixed* the roots later passes sound (absolute bar), *authored* the gather's bars."""

    blocks: list[tuple[int, int, str]]
    climax: int | None
    liquidation: int | None
    break_plan: BreakPlan
    roots: tuple[int, ...]
    phrases: tuple[Phrase, ...]
    fixed: Mapping[int, FixedRoot]
    authored: frozenset[int]


def plan_body_roots(
    *, blocks: list[tuple[int, int, str]], probe: GestureCell, key_journey: list[tuple[int, str]],
    cadences: list[CadenceSpec], brief: ResolvedBrief, total_bars: int, content_rng: RngSource,
    tracer: Tracer = NULL_TRACER,
) -> BodyRoots:
    """Settle the tiling under the break plan (no root is read there), state the fixed roots off it,
    walk the body against them -- the phrased body is `content_rng`'s first consumer -- and then decide the
    swell's co-run against the phrase plan (`realise_break`: the comma's precedence, A3b N2)."""
    blocks, climax, liquidation, break_plan = plan_break(
        blocks=blocks, probe=probe, key_journey=key_journey, home=brief.home_key,
        total_bars=total_bars, brief=brief, tracer=tracer)
    gather: tuple[int, int] | None = gather_block_range(blocks=blocks, brief=brief)
    authored: frozenset[int] = frozenset(range(gather[0], sum(gather))) if gather else frozenset()
    body_bars: int = sum(bars for _s, bars, _d in blocks)
    if not body_bars:
        return BodyRoots(blocks, climax, liquidation, break_plan, (), (), {}, authored)
    fixed: dict[int, FixedRoot] = fixed_body_roots(
        blocks=blocks, cadences=cadences, key_journey=key_journey, brief=brief, gather=gather)
    for bar, root in sorted(fixed.items()):
        tracer.trace_decision(f"L2h Fixed root: bar {bar} sounds {root.key}:{root.degree}"
                              + (" (held)" if root.hold else "") + (" (approach-guarded)" if root.approach else ""))
    roots, phrases = plan_phrased_body(
        start_bar=blocks[0][0], bars=body_bars, key_journey=key_journey, rng=content_rng,
        terminal_close=OPEN_CLOSE, max_root_run=brief.body_max_root_run, fixed=fixed)
    roots = sequence_climax_panel(body_roots=roots, blocks=blocks, climax=climax)
    break_plan = realise_break(plan=break_plan, phrases=phrases, tracer=tracer)
    return BodyRoots(blocks, climax, liquidation, break_plan, roots, phrases, fixed, authored)


def fixed_body_roots(
    *, blocks: list[tuple[int, int, str]], cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    brief: ResolvedBrief, gather: tuple[int, int] | None,
) -> dict[int, FixedRoot]:
    """Absolute body bar -> the root a later pass sounds there: the tail (the gather's arc, else the
    final prep's V/V and V, else the terminal contract) and every voiced seam's pivot."""
    last: int = blocks[-1][0] + blocks[-1][1] - 1
    final: CadenceSpec = max(cadences, key=lambda c: c.bar)
    fixed: dict[int, FixedRoot] = tail_roots(
        last=last, final=final, home=brief.home_key, key_journey=key_journey, gather=gather)
    prep: bool = gather is None and takes_dominant_prep(cadence=final)
    owned: frozenset[int] = (frozenset({last - 1, last}) if prep else frozenset()) | (
        frozenset(range(gather[0], sum(gather))) if gather else frozenset())
    for bar in range(blocks[0][0] + 1, last + 1):
        outgoing: str = key_at_bar(key_journey=key_journey, bar=bar - 1)
        incoming: str = key_at_bar(key_journey=key_journey, bar=bar)
        if outgoing == incoming or not voices_seam(
                from_key=outgoing, incoming=incoming, arrival_owned=bar in owned,
                outgoing_family=_family(blocks=blocks, bar=bar - 1, brief=brief)):
            continue
        assert bar - 1 not in fixed, (
            f"bar {bar - 1} is both the tail's fixed root {fixed[bar - 1]} and a voiced seam's pivot: a pass "
            f"sounds two chords on one bar -- voices_seam must leave an owned arrival un-voiced")
        fixed[bar - 1] = FixedRoot(key=outgoing, degree=_PIVOT_ROOT)
    return fixed


def tail_roots(
    *, last: int, final: CadenceSpec, home: str, key_journey: list[tuple[int, str]],
    gather: tuple[int, int] | None,
) -> dict[int, FixedRoot]:
    """The body's last bars as they sound: the gather's V7 (held after its first bar) then its tonic,
    in the home key the arc is written in; else the final prep's V/V (approach-guarded) then V, in the
    cadence's key; else the terminal contract, truncated to the terminal key region like a close. Public
    because the sectional Form's walk states the same tail (`composition_model.sectional_plan`, A007)."""
    if gather is not None:
        start, bars = gather
        arc: dict[int, FixedRoot] = {
            b: FixedRoot(key=home, degree=_DOMINANT, hold=b > start) for b in range(start, start + bars - 1)}
        return {**arc, start + bars - 1: FixedRoot(key=home, degree=_TONIC)}
    if takes_dominant_prep(cadence=final):
        return {last - 1: FixedRoot(key=final.local_key, degree=_V_OF_V,
                                    approach=final_approach(home=final.local_key)),
                last: FixedRoot(key=final.local_key, degree=_DOMINANT)}
    key: str = key_at_bar(key_journey=key_journey, bar=last)
    region: tuple[int, ...] = (
        (last - 1, last) if key_at_bar(key_journey=key_journey, bar=last - 1) == key else (last,))
    return {b: FixedRoot(key=key, degree=d) for b, d in zip(region, TONIC_CLOSE[-len(region):])}


def _family(*, blocks: list[tuple[int, int, str]], bar: int, brief: ResolvedBrief) -> str:
    """The figure family the grid will read on *bar*: its block's device's (`device_family`)."""
    device: str = next(dev for start, bars, dev in blocks if start <= bar < start + bars)
    return device_family(recipe=recipes().device(device), contract=brief.contract)
