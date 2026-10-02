"""nvoice_plan_blocks -- the device blocks, climax, liquidation, break plan and body roots a device_schedule plan
was BUILT with, re-derived by HEAD's own functions and PROVED against the plan, with the plan's owner schedule.

`FormalPlan` carries none of the first five, and census items (iii)-(v) need them (prelude_voices.md sec 10 S0,
N=2 census). `device_blocks` re-runs the prefix of `DeviceScheduleModel.build_spans` that makes them, from the
same inputs the planner handed it: the tiling with the spine's required seams, the probe cell off its own salted
stream, and `plan_body_roots` -- build_spans' own prefix (#0527): `plan_break` over the plan's own key journey
(`plan.key_areas`, the post-align journey build_spans received), then the phrased body roots off a FRESH content
stream (formal_planner makes the stream fresh and the phrased body is its first consumer). It does NOT read
`emit_plan_tree`'s tiling, which omits the climax widen. The owner schedule is then re-derived by production's own
`plan_spun_owners` (planner.spun_owner_plan, the dispatch by the preset's tenure law) over those post-plan_break blocks, with the arguments build_spans hands it.

A RE-DERIVATION MUST PROVE ITSELF, so three self-checks are ASSERTED on every plan: (a) the blocks tile exactly
the bars the plan's figuration spans cover; (b) every figuration span lies inside exactly one block; (c) the
re-derived owner schedule IS the one the plan carries (`FormalPlan.owner_schedule`), turn for turn, owner and
cause, over exactly the blocks' bars (`verify_schedule`), and every figuration bar's lead part is the schedule's
owner there (`verify_blocks`, both stated in the census's role words). (c) covers EVERY body bar and EVERY cause -- the swap turns, the migration run, a
D.solo's drawn register, a develop rosalia, a plain spin and a pedal -- not the swap blocks alone. A failing
check stops the census: the blocks the items would read are not the plan's.

`block_roles` and `planned_roles` are the trade census's view (plan_census_trade_roles' P sweep): the swap
blocks' roles at a period production never draws, by production's owner arithmetic. At the plan's own period
`plan_census_trade.trade_inputs` and `head_row` prove them against the plan, whose roles (c) proved.

ONE CLOCK IS THREADED (the S2 build plan's S2.1, tests H4). The period_pair law's roll inputs -- the turn ratio, the
coprimality key and the piece fraction the period halves at -- are a `CensusClock` every census function is HANDED,
never one it reads for itself: `block_roles`, `planned_roles` and `device_blocks` here, `swap_blocks`, `roll` and
their callers in plan_census_trade_roles. The N=2 census hands `head_clock`, the clock HEAD's plans are built with
(`two_voice_clock`'s ratio and key, the swap recipe's `swap_halves_at`); `nvoice_s2_clock` hands the N=3 law's
(ratio 1.60, halving None) to re-roll the same blocks. A call that PROVES a HEAD plan (`planned_roles`,
`device_blocks`) refuses any clock but HEAD's (`assert_head_clock`): a halving off the recipe's would be two homes for
one value.

PRIVATE CROSS-MODULE READ, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.device_schedule_model._CELL_RNG_SALT`. It IS the engine's own salt; restating it here would be
the worse defect.
"""
from __future__ import annotations

import dataclasses
import random
from collections import Counter
from dataclasses import dataclass
from itertools import zip_longest
from typing import Mapping, Sequence

from common.constants import SEED_CONTENT_VARIANT_SALT
from common.domain import FigurationSpec
from common.domain_owner_schedule import OwnerSchedule
from common.formation_binding import load_default_binding
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_geometry import recipes, tiled_blocks
from composition_model.device_schedule_model import _CELL_RNG_SALT, DeviceScheduleModel
from composition_model.device_schedule_solo import solo_lead_part
from composition_model.device_schedule_sounding_roots import plan_body_roots
from composition_model.device_schedule_spine import has_journey_spine, spine_required_boundaries
from device_schedule.device_schedule_contract import swap_period
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from nvoice_plan_read import DONE, PlanRead
from planner.break_plan import BreakPlan
from planner.device_schedule_owner import migrated, press_bar, swap_roles
from planner.owner_clock import owner_parts, two_voice_clock
from planner.spun_owner_plan import plan_spun_owners
from planner.texture_preset_load import load_texture_preset
from tracer import NULL_TRACER

Block = tuple[int, int, str]   # (start_bar, bars, device), as tiled_blocks and plan_break state it
# The census's two-part view: the default binding's rotation (first part, foundation) and each part's word, the
# formation's `label:` (soprano / bass on every two-part formation), the role vocabulary this census speaks.
_FORMATION = load_default_binding(voice_count=2).formation
_ROTATION: tuple[int, int] = (_FORMATION.first_in_order(), _FORMATION.foundation())
LEAD_LABELS: dict[int, str] = {part: _FORMATION.label_of(part) for part in _ROTATION}


@dataclass(frozen=True)
class CensusClock:
    """The period_pair law's roll inputs, threaded as ONE value (module docstring): the upper : lower turn ratio the
    bass turn is ranked by, the role-period coprimality key, and the fraction of the piece at which the period
    halves (None = never). It is production's `PeriodClock` (ratio, key) plus the halving S2.5 adds to it, stated
    tools-side because production has no such clock yet; it RETIRES at S2.5, when `PeriodClock` gains `halves_at`,
    `owner_clock` builds it and `plan_owner_schedule` takes it, and the census tools take the preset's clock through
    `owner_clock`. Until then `device_blocks` can only ASSERT the clock it is handed: `plan_owner_schedule` builds
    HEAD's itself."""
    ratio: float
    coprime: int
    halves_at: float | None


def head_clock(*, devices: Mapping[str, DeviceRecipe]) -> CensusClock:
    """The clock HEAD's N=2 plans are built with: `two_voice_clock`'s ratio and key, and the swap recipes' ONE
    `swap_halves_at` (two would be two clocks in one vocabulary)."""
    base = two_voice_clock(devices=devices)
    halvings = {r.swap_halves_at for r in devices.values() if r.swap_period_bars is not None}
    assert len(halvings) == 1, (
        f"head_clock: the swap recipes halve at {sorted(halvings, key=repr)}; HEAD's N=2 clock halves at ONE "
        f"fraction, the swap recipe's (base_recipes.yaml swap_halves_at)")
    return CensusClock(ratio=base.ratio, coprime=base.coprime, halves_at=next(iter(halvings)))


def assert_head_clock(*, clock: CensusClock, devices: Mapping[str, DeviceRecipe], where: str) -> None:
    """An N=2 call PROVES a HEAD plan, so the clock it is handed must be the one that plan was built with
    (`head_clock`), field for field: a halving that disagrees with the swap recipe's `swap_halves_at` is two homes
    for one value, and another ratio or key is another law. Refused, naming the fields."""
    head = head_clock(devices=devices)
    wrong = {f.name: (getattr(clock, f.name), getattr(head, f.name)) for f in dataclasses.fields(CensusClock)
             if getattr(clock, f.name) != getattr(head, f.name)}
    assert not wrong, (
        f"{where}: an N=2 call proves a HEAD plan, so it takes HEAD's clock; field -> (handed, HEAD's: "
        f"two_voice_clock and the swap recipe's swap_halves_at): {wrong}. Another clock only re-rolls the blocks "
        f"(plan_census_trade_roles.roll); it never proves an N=2 plan")


@dataclass(frozen=True)
class DeviceBlocks:
    blocks: tuple[Block, ...]      # post-plan_break: the blocks the devices were realised over
    climax: int | None             # block index of the climax panel
    liquidation: int | None        # block index of the liquidation panel
    break_plan: BreakPlan
    body_roots: tuple[int, ...]    # one root degree per body bar, as the devices spent them
    checked_bars: int              # body bars self-check (c) proved: every bar of every block, whatever its cause
    checked_by_cause: Mapping[str, int]   # owner cause -> the bars of it (c) proved; sums to checked_bars


def device_blocks(read: PlanRead, *, clock: CensusClock) -> DeviceBlocks:
    """The blocks a DeviceScheduleModel plan was built with, proved against the plan (self-checks a, b, c). The
    schedule is re-derived by production's `plan_owner_schedule`, which builds HEAD's clock itself, so *clock* is
    asserted to be that clock (`assert_head_clock`): the census proves a plan with the clock it was built with."""
    assert read.stage_reached == DONE and read.brief is not None and read.plan is not None, (
        f"device_blocks: {read.genre} seed {read.seed} has no finished plan (stage {read.stage_reached})")
    assert isinstance(read.model, DeviceScheduleModel), (
        f"device_blocks: {read.genre} is a {type(read.model).__name__} plan, not a device_schedule one")
    assert_head_clock(clock=clock, devices=recipes().devices, where=f"device_blocks ({read.genre} seed {read.seed})")
    brief, plan = read.brief, read.plan
    assert plan.key_areas, f"device_blocks: {read.genre} seed {read.seed} records no key journey"
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    tiled = tiled_blocks(brief=brief, total_bars=plan.total_bars, cadence_bars=cadence_bars, required_boundaries=(
        spine_required_boundaries(brief=brief, home=brief.home_key, total_bars=plan.total_bars)
        if has_journey_spine(brief=brief) else frozenset()))
    body_bars = sum(bars for _s, bars, _d in tiled)
    assert body_bars, f"device_blocks: {read.genre} seed {read.seed} tiles no body bar"
    journey = list(plan.key_areas)
    body = plan_body_roots(
        blocks=tiled, probe=draw_cell(brief=brief, rng=random.Random(brief.seed + _CELL_RNG_SALT)),
        key_journey=journey, cadences=list(plan.cadences), brief=brief, total_bars=plan.total_bars,
        content_rng=random.Random(brief.seed + SEED_CONTENT_VARIANT_SALT))
    blocks, body_roots, climax, liquidation, break_plan = (
        body.blocks, body.roots, body.climax, body.liquidation, body.break_plan)
    schedule = plan_spun_owners(
        law=load_texture_preset(name=brief.texture).clock.law,
        blocks=blocks, devices=recipes().devices, contract=brief.contract, total_bars=plan.total_bars,
        migration=break_plan.migration, seed=brief.seed, corun=break_plan.corun, formation=read.scoring.formation,
        principal_of=read.scoring.formation.principal_of, parts=owner_parts(texture=brief.texture, scoring=read.scoring),
        solo_part=solo_lead_part(brief=brief, formation=read.scoring.formation), tracer=NULL_TRACER)
    checked = verify_blocks(blocks=blocks, figurations=plan.figurations, planned=owner_roles(schedule))
    by_cause = verify_schedule(derived=schedule, carried=plan.owner_schedule, blocks=blocks)
    return DeviceBlocks(blocks=tuple(blocks), climax=climax, liquidation=liquidation, break_plan=break_plan,
                        body_roots=tuple(body_roots), checked_bars=checked, checked_by_cause=by_cause)


def owner_roles(schedule: OwnerSchedule) -> dict[int, str]:
    """bar -> the schedule's owner as its lead role, for every bar it owns."""
    return {bar: LEAD_LABELS[t.owner] for t in schedule.turns for bar in range(t.start, t.start + t.bars)}


def block_roles(*, start: int, bars: int, swap: int | None, halve_from: int | None,
                migration: tuple[int, int] | None, clock: CensusClock) -> list[str]:
    """One swap block's per-bar lead roles at the period *swap*, by production's owner arithmetic
    (planner.device_schedule_owner): `swap_roles` at *clock*'s ratio and coprimality key (all soprano when the
    contract fixes the division, swap None), then every bar of the migration run sunk to the bass (`migrated`;
    None = the pre-migrate roles), as `plan_owner_schedule` composes them for a trade block. *halve_from* is the
    press bar the caller placed from the clock's halving, or None where it rolls without one."""
    assert bars > 0, f"block_roles: a block at bar {start} of {bars} bars is empty"
    parts = [_ROTATION[0]] * bars if swap is None else swap_roles(
        bars=bars, swap=swap, start_bar=start, halve_from=halve_from, ratio=clock.ratio, coprime=clock.coprime,
        rotation=_ROTATION)
    return [LEAD_LABELS[_ROTATION[1]] if migrated(bar=start + i, migration=migration) else LEAD_LABELS[part]
            for i, part in enumerate(parts)]


def planned_roles(*, blocks: Sequence[Block], contract: str, total_bars: int,
                  migration: tuple[int, int] | None, clock: CensusClock) -> dict[int, str]:
    """bar -> the lead role HEAD gives it, for every bar of every SWAP block (a recipe with a swap period), at
    the recipe's period under *contract*, halving at production's `press_bar` of the clock's halving: the trade
    census's view. It proves a HEAD plan, so *clock* must be HEAD's (`assert_head_clock`). The whole schedule,
    every bar and every cause, is `device_blocks`' self-check (c)."""
    assert_head_clock(clock=clock, devices=recipes().devices, where="planned_roles")
    out: dict[int, str] = {}
    for start, bars, device in blocks:
        recipe = recipes().device(device)
        if recipe.swap_period_bars is None:
            continue
        roles = block_roles(start=start, bars=bars, clock=clock,
                            halve_from=press_bar(halves_at=clock.halves_at, total_bars=total_bars),
                            swap=swap_period(contract=contract, recipe_swap=recipe.swap_period_bars),
                            migration=migration)
        out.update(zip(range(start, start + bars), roles))
    return out


def verify_blocks(*, blocks: Sequence[Block], figurations: Sequence[FigurationSpec],
                  planned: Mapping[int, str]) -> int:
    """Self-checks (a), (b), and (c)'s per-bar half over the bars *planned* names, ASSERTED; returns the number
    of bars (c) checked. `device_blocks` hands it the whole owner schedule (every body bar); the trade census
    its swap-block bars (`planned_roles`). A span's lead part is read in the census's word for it (`LEAD_LABELS`)."""
    block_bars = [b for s, n, _d in blocks for b in range(s, s + n)]
    role_at = {b: LEAD_LABELS[f.lead_part] for f in figurations for b in range(f.start_bar, f.start_bar + f.bars)}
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
    # The plan's turns carry the echo marks the runner plan stamps after the schedule (figure_memory.md S5); the
    # blocks alone cannot re-derive them, so ownership is compared without the mark.
    differ = [(i, got, want) for i, (got, want) in enumerate(zip_longest(
        derived.turns, [dataclasses.replace(t, mark=frozenset()) for t in carried.turns])) if got != want]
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
