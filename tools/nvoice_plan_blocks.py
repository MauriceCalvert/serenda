"""nvoice_plan_blocks -- the device blocks, climax, liquidation, break plan and body roots a device_schedule plan
was BUILT with, re-derived by HEAD's own functions and PROVED against the plan, with the plan's owner schedule.

`FormalPlan` carries none of the first five, and census items (iii)-(v) need them (prelude_voices.md sec 10 S0,
N=2 census). `device_blocks` re-runs the prefix of `DeviceScheduleModel.build_spans` that makes them, from the
same inputs the planner handed it: the tiling with the spine's required seams, the probe cell off its own salted
stream, the phrased body roots off a FRESH content stream (formal_planner makes the stream fresh and
`plan_phrased_body` is its first consumer), and `plan_break` over the plan's own key journey (`plan.key_areas`,
the post-align journey build_spans received). It does NOT read `emit_plan_tree`'s tiling, which omits the
climax widen. The owner schedule is then re-derived by production's own `plan_owner_schedule`
(planner.device_schedule_owner) over those post-plan_break blocks, with the arguments build_spans hands it.

A RE-DERIVATION MUST PROVE ITSELF, so three self-checks are ASSERTED on every plan: (a) the blocks tile exactly
the bars the plan's figuration spans cover; (b) every figuration span lies inside exactly one block; (c) the
re-derived owner schedule IS the one the plan carries (`FormalPlan.owner_schedule`), turn for turn, owner and
cause, over exactly the blocks' bars (`verify_schedule`), and every figuration bar's lead role is the schedule's
owner there (`verify_blocks`). (c) covers EVERY body bar and EVERY cause -- the swap turns, the migration run, a
D.solo's drawn register, a develop rosalia, a plain spin and a pedal -- not the swap blocks alone. A failing
check stops the census: the blocks the items would read are not the plan's.

`block_roles` and `planned_roles` are the trade census's view (plan_census_trade_roles' P sweep): the swap
blocks' roles at a period production never draws, by production's owner arithmetic. At the plan's own period
`plan_census_trade.trade_inputs` and `head_row` prove them against the plan, whose roles (c) proved.

PRIVATE CROSS-MODULE READ, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.device_schedule_model._CELL_RNG_SALT`. It IS the engine's own salt; restating it here would be
the worse defect.
"""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from itertools import zip_longest
from typing import Mapping, Sequence

from common.constants import FIGURATION_LEAD_BASS, FIGURATION_LEAD_SOPRANO, SEED_CONTENT_VARIANT_SALT
from common.domain import FigurationSpec
from common.domain_span_texture import OwnerSchedule
from composition_model.device_schedule_break import plan_break
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_geometry import recipes, tiled_blocks
from composition_model.device_schedule_model import _CELL_RNG_SALT, DeviceScheduleModel
from composition_model.device_schedule_solo import solo_lead_role
from composition_model.device_schedule_spine import has_journey_spine, spine_required_boundaries
from device_schedule.device_schedule_contract import swap_period
from nvoice_plan_read import DONE, PlanRead
from planner.break_plan import BreakPlan
from planner.device_schedule_owner import migrated, plan_owner_schedule, press_bar, swap_roles, two_voice_clock
from planner.harmonic_grammar import TONIC_CLOSE
from planner.phrase_plan import plan_phrased_body

Block = tuple[int, int, str]   # (start_bar, bars, device), as tiled_blocks and plan_break state it


@dataclass(frozen=True)
class DeviceBlocks:
    blocks: tuple[Block, ...]      # post-plan_break: the blocks the devices were realised over
    climax: int | None             # block index of the climax panel
    liquidation: int | None        # block index of the liquidation panel
    break_plan: BreakPlan
    body_roots: tuple[int, ...]    # one root degree per body bar, as the devices spent them
    checked_bars: int              # body bars self-check (c) proved: every bar of every block, whatever its cause
    checked_by_cause: Mapping[str, int]   # owner cause -> the bars of it (c) proved; sums to checked_bars


def device_blocks(read: PlanRead) -> DeviceBlocks:
    """The blocks a DeviceScheduleModel plan was built with, proved against the plan (self-checks a, b, c)."""
    assert read.stage_reached == DONE and read.brief is not None and read.plan is not None, (
        f"device_blocks: {read.genre} seed {read.seed} has no finished plan (stage {read.stage_reached})")
    assert isinstance(read.model, DeviceScheduleModel), (
        f"device_blocks: {read.genre} is a {type(read.model).__name__} plan, not a device_schedule one")
    brief, plan = read.brief, read.plan
    assert plan.key_areas, f"device_blocks: {read.genre} seed {read.seed} records no key journey"
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    tiled = tiled_blocks(brief=brief, total_bars=plan.total_bars, cadence_bars=cadence_bars, required_boundaries=(
        spine_required_boundaries(brief=brief, home=brief.home_key, total_bars=plan.total_bars)
        if has_journey_spine(brief=brief) else frozenset()))
    body_bars = sum(bars for _s, bars, _d in tiled)
    assert body_bars, f"device_blocks: {read.genre} seed {read.seed} tiles no body bar"
    journey = list(plan.key_areas)
    roots, _phrases = plan_phrased_body(
        start_bar=tiled[0][0], bars=body_bars, key_journey=journey,
        rng=random.Random(brief.seed + SEED_CONTENT_VARIANT_SALT), terminal_close=TONIC_CLOSE,
        max_root_run=brief.body_max_root_run)
    blocks, body_roots, climax, liquidation, break_plan = plan_break(
        blocks=tiled, probe=draw_cell(brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT)),
        key_journey=journey, home=brief.home_key, total_bars=plan.total_bars, body_roots=roots, brief=brief)
    schedule = plan_owner_schedule(
        blocks=blocks, devices=recipes().devices, contract=brief.contract, total_bars=plan.total_bars,
        migration=break_plan.migration, solo_role=solo_lead_role(brief=brief), seed=brief.seed)
    checked = verify_blocks(blocks=blocks, figurations=plan.figurations, planned=owner_roles(schedule))
    by_cause = verify_schedule(derived=schedule, carried=plan.owner_schedule, blocks=blocks)
    return DeviceBlocks(blocks=tuple(blocks), climax=climax, liquidation=liquidation, break_plan=break_plan,
                        body_roots=tuple(body_roots), checked_bars=checked, checked_by_cause=by_cause)


def owner_roles(schedule: OwnerSchedule) -> dict[int, str]:
    """bar -> the schedule's owner (a lead role), for every bar it owns."""
    return {bar: t.owner for t in schedule.turns for bar in range(t.start, t.start + t.bars)}


def block_roles(*, start: int, bars: int, swap: int | None, halve_from: int | None,
                migration: tuple[int, int] | None) -> list[str]:
    """One swap block's per-bar lead roles at the period *swap*, by production's owner arithmetic under the N=2
    clock (planner.device_schedule_owner): `swap_roles` at the clock's ratio and coprimality key (all soprano
    when the contract fixes the division, swap None), then every bar of the migration run sunk to the bass
    (`migrated`; None = the pre-migrate roles), as `plan_owner_schedule` composes them for a trade block."""
    assert bars > 0, f"block_roles: a block at bar {start} of {bars} bars is empty"
    clock = two_voice_clock(devices=recipes().devices)
    roles = [FIGURATION_LEAD_SOPRANO] * bars if swap is None else swap_roles(
        bars=bars, swap=swap, start_bar=start, halve_from=halve_from, ratio=clock.ratio, coprime=clock.coprime)
    return [FIGURATION_LEAD_BASS if migrated(bar=start + i, migration=migration) else role
            for i, role in enumerate(roles)]


def planned_roles(*, blocks: Sequence[Block], contract: str, total_bars: int,
                  migration: tuple[int, int] | None) -> dict[int, str]:
    """bar -> the lead role HEAD gives it, for every bar of every SWAP block (a recipe with a swap period), at
    the recipe's period under *contract*, halving at production's `press_bar`: the trade census's view. The
    whole schedule, every bar and every cause, is `device_blocks`' self-check (c)."""
    out: dict[int, str] = {}
    for start, bars, device in blocks:
        recipe = recipes().device(device)
        if recipe.swap_period_bars is None:
            continue
        roles = block_roles(start=start, bars=bars,
                            halve_from=press_bar(halves_at=recipe.swap_halves_at, total_bars=total_bars),
                            swap=swap_period(contract=contract, recipe_swap=recipe.swap_period_bars),
                            migration=migration)
        out.update(zip(range(start, start + bars), roles))
    return out


def verify_blocks(*, blocks: Sequence[Block], figurations: Sequence[FigurationSpec],
                  planned: Mapping[int, str]) -> int:
    """Self-checks (a), (b), and (c)'s per-bar half over the bars *planned* names, ASSERTED; returns the number
    of bars (c) checked. `device_blocks` hands it the whole owner schedule (every body bar); the trade census
    its swap-block bars (`planned_roles`)."""
    block_bars = [b for s, n, _d in blocks for b in range(s, s + n)]
    role_at = {b: f.lead_role for f in figurations for b in range(f.start_bar, f.start_bar + f.bars)}
    assert len(block_bars) == len(set(block_bars)), f"verify_blocks: the blocks overlap: {list(blocks)}"
    assert sum(f.bars for f in figurations) == len(role_at), "verify_blocks: the plan's figuration spans overlap"
    assert set(block_bars) == set(role_at), (
        f"verify_blocks (a): the blocks tile bars {sorted(set(block_bars) ^ set(role_at))} the figuration body "
        f"does not, or miss bars it covers")
    crossing = [(f.start_bar, f.bars) for f in figurations
                if sum(s <= f.start_bar and f.start_bar + f.bars <= s + n for s, n, _d in blocks) != 1]
    assert not crossing, f"verify_blocks (b): figuration spans {crossing} do not lie inside exactly one block"
    wrong = {b: (want, role_at.get(b)) for b, want in sorted(planned.items()) if role_at.get(b) != want}
    assert not wrong, f"verify_blocks (c): bar -> (HEAD's role, the plan's): {wrong}"
    return len(planned)


def verify_schedule(*, derived: OwnerSchedule, carried: OwnerSchedule | None,
                    blocks: Sequence[Block]) -> dict[str, int]:
    """Self-check (c)'s schedule half, ASSERTED: the plan carries an owner schedule, the re-derived one equals it
    turn for turn (owner AND cause, so a bar owned right for the wrong reason is caught), and it owns exactly the
    blocks' bars, so `verify_blocks` over its roles checked every body bar. Returns cause -> its bars."""
    assert carried is not None, (
        "verify_schedule (c): the plan carries no owner schedule; a device_schedule plan plans one "
        "(FormalPlan.owner_schedule)")
    differ = [(i, got, want) for i, (got, want) in enumerate(zip_longest(derived.turns, carried.turns))
              if got != want]
    assert not differ, f"verify_schedule (c): turn index -> (re-derived, the plan's): {differ}"
    block_bars = {b for s, n, _d in blocks for b in range(s, s + n)}
    owned = set(owner_roles(derived))
    assert owned == block_bars, (
        f"verify_schedule (c): the schedule owns bars {sorted(owned ^ block_bars)} the blocks do not tile, or "
        f"misses bars they tile")
    by_cause: Counter[str] = Counter()
    for t in derived.turns:
        by_cause[t.cause] += t.bars
    return dict(sorted(by_cause.items()))
