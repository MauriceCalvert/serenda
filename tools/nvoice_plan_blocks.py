"""nvoice_plan_blocks -- the device blocks, climax, liquidation, break plan and body roots a device_schedule plan
was BUILT with, re-derived by HEAD's own functions and PROVED against the plan.

`FormalPlan` carries none of them, and census items (iii)-(v) need them (prelude_voices.md sec 10 S0, N=2
census). `device_blocks` re-runs the prefix of `DeviceScheduleModel.build_spans` that makes them, from the same
inputs the planner handed it: the tiling with the spine's required seams, the probe cell off its own salted
stream, the phrased body roots off a FRESH content stream (formal_planner makes the stream fresh and
`plan_phrased_body` is its first consumer), and `plan_break` over the plan's own key journey (`plan.key_areas`,
the post-align journey build_spans received). It does NOT read `emit_plan_tree`'s tiling, which omits the
climax widen.

A RE-DERIVATION MUST PROVE ITSELF, so three self-checks are ASSERTED on every plan (`verify_blocks`): (a) the
blocks tile exactly the bars the plan's figuration spans cover; (b) every figuration span lies inside exactly
one block; (c) every bar of every swap block carries the lead role HEAD's own `_swap_roles` + `_migrate` give it
under the piece's contract and press bar -- all soprano before the migration on a fixed contract, as `_spin`
does. A failing check stops the census: the blocks the items would read are not the plan's.

PRIVATE CROSS-MODULE READS, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.device_schedule_model._CELL_RNG_SALT`, `device_schedule.device_schedule_device_isa._swap_roles`
and `._migrate`. Each IS the engine's own rule; restating one here would be the worse defect.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Mapping, Sequence

from common.constants import SEED_CONTENT_VARIANT_SALT
from common.domain import FigurationSpec
from composition_model.device_schedule_break import plan_break
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_geometry import recipes, tiled_blocks
from composition_model.device_schedule_model import _CELL_RNG_SALT, DeviceScheduleModel
from composition_model.device_schedule_spine import has_journey_spine, spine_required_boundaries
from device_schedule.device_schedule_contract import swap_period
from device_schedule.device_schedule_device_isa import _migrate, _swap_roles, press_bar
from nvoice_plan_read import DONE, PlanRead
from planner.break_plan import BreakPlan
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
    checked_bars: int              # swap-block bars self-check (c) proved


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
    planned = planned_roles(blocks=blocks, contract=brief.contract, total_bars=plan.total_bars,
                            migration=break_plan.migration)
    checked = verify_blocks(blocks=blocks, figurations=plan.figurations, planned=planned)
    return DeviceBlocks(blocks=tuple(blocks), climax=climax, liquidation=liquidation, break_plan=break_plan,
                        body_roots=tuple(body_roots), checked_bars=checked)


def block_roles(*, start: int, bars: int, swap: int | None, halve_from: int | None,
                migration: tuple[int, int] | None) -> list[str]:
    """One swap block's per-bar lead roles, exactly as `_spin` makes them: HEAD's `_swap_roles` (all soprano
    when the contract fixes the division, swap None), then `_migrate` (None = the pre-migrate roles)."""
    assert bars > 0, f"block_roles: a block at bar {start} of {bars} bars is empty"
    roles = ["soprano"] * bars if swap is None else _swap_roles(bars=bars, swap=swap, start_bar=start,
                                                                halve_from=halve_from)
    return _migrate(roles=roles, start_bar=start, migration=migration)


def planned_roles(*, blocks: Sequence[Block], contract: str, total_bars: int,
                  migration: tuple[int, int] | None) -> dict[int, str]:
    """bar -> the lead role HEAD gives it, for every bar of every SWAP block (a recipe with a swap period)."""
    out: dict[int, str] = {}
    for start, bars, device in blocks:
        recipe = recipes().device(device)
        if recipe.swap_period_bars is None:
            continue
        roles = block_roles(start=start, bars=bars, halve_from=press_bar(recipe=recipe, total_bars=total_bars),
                            swap=swap_period(contract=contract, recipe_swap=recipe.swap_period_bars),
                            migration=migration)
        out.update(zip(range(start, start + bars), roles))
    return out


def verify_blocks(*, blocks: Sequence[Block], figurations: Sequence[FigurationSpec],
                  planned: Mapping[int, str]) -> int:
    """Self-checks (a), (b), (c), ASSERTED; returns the number of bars (c) checked."""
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
