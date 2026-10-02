"""The `rotation` tenure law on a SPUN Form (stage KB3.2: output/nvoice_parts/kb3/design.md; nvoice_parts.md S4.2): who
carries the running figure, bar by bar, on a formation that rotates its lead among three or more parts.

WHEN: only at an event the Form already makes (`spun_lead_events`): each device block's start after the first, the
migration run's first bar and the bar after it, the co-run (swell) panel's first bar -- never inside the panel, which
holds its first bar's lead (`device_schedule_owner.held_corun`). Swap turns are no event: they are `period_pair`'s
arithmetic (keyboard N=2 only).
WHO / HOW LONG: `planner.rotation_law.rotation_order` -- the longest-waiting eligible part, each turn the FORMATION's
tenure, ties on the Form's own lead stream (`SEED_FORM_LEAD_SALT`). Two constraints of the spun vocabulary:
- a migration run is the FOUNDATION's (the figure sinks into the bass, as at N=2): its events are FIXED to it,
  over the bars the run is REALISED on -- trade blocks only (`device_schedule_owner.migrated_bars`, both laws');
- the foundation never leads a pedal block (it holds the pedal's degree; the device ISA refuses otherwise): it is
  not seatable at a pedal's start, so a foundation lead hands over there (`rotation_order`'s rung 2) or refuses.
The preset's per-cause selectors (pedal, develop, spin, migration) and the per-piece solo part are NOT read here:
the lead is the rotation's at every bar, and a D.solo is the lead alone.
PER BAR: the owner is the turn's lead; the cause the device's (`_bar_causes`, over `device_schedule_owner.
block_cause`, the one map both laws read): a trade block is a plain `spin` (no carrier swap above N=2), `migration`
over its realised run, `develop`, `solo`, `pedal`; `swell` over the co-run panel.
THE GUARANTEE: `every_part_turn` (`lead_guarantee`) HARD over the FINAL schedule's lead runs, the co-run bars
excluded (a co-run turn does not count, S4.2); a one-bar last turn before the close is traced by name.
"""
from __future__ import annotations

import random
from collections.abc import Callable, Mapping, Sequence

from common.constants_form import SEED_FORM_LEAD_SALT
from common.constants_texture import OWNER_CAUSE_MIGRATION, OWNER_CAUSE_SPIN, OWNER_CAUSE_SWELL
from common.domain_formation import Formation
from common.domain_owner_schedule import OwnerSchedule, of_bars
from device_schedule.device_schedule_contract import admits_migration
from device_schedule.device_schedule_device_isa import POLICY_PEDAL
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from planner.device_schedule_owner import block_cause, held_corun, is_trade, migrated_bars
from planner.lead_guarantee import assert_every_part_turn
from planner.rotation_law import MIN_TURN_BARS, Turn, rotation_order
from tracer import Tracer

Block = tuple[int, int, str]   # (start bar, bars, device)


def spun_lead_events(*, blocks: Sequence[Block], migrated: frozenset[int], corun: tuple[int, int] | None) -> list[int]:
    """The bars at which the lead may change (module docstring), ascending, inside the body after its first bar: the
    REALISED migration's edges (`device_schedule_owner.migrated_bars`) among them."""
    first, end = blocks[0][0], blocks[-1][0] + blocks[-1][1]
    bars = {start for start, _b, _d in blocks[1:]}
    bars |= {b for b in migrated if b - 1 not in migrated} | {b + 1 for b in migrated if b + 1 not in migrated}
    if corun is not None:
        bars = {b for b in bars | {corun[0]} if not corun[0] < b < corun[0] + corun[1]}
    return sorted(b for b in bars if first < b < end)


def _bar_causes(*, blocks: Sequence[Block], devices: Mapping[str, DeviceRecipe], migrated: frozenset[int]) -> list[str]:
    """Each body bar's cause (module docstring): a non-trade block's `block_cause`; a trade bar `migration` where the
    run is realised, else a plain `spin` (no carrier swap above N=2)."""
    causes: list[str] = []
    for start, bars, device in blocks:
        recipe = devices[device]
        cause = OWNER_CAUSE_SPIN if is_trade(recipe) else block_cause(recipe)
        causes.extend(OWNER_CAUSE_MIGRATION if start + i in migrated else cause for i in range(bars))
    return causes


def _lead_turns(*, blocks: Sequence[Block], devices: Mapping[str, DeviceRecipe], migrated: frozenset[int],
                corun: tuple[int, int] | None, formation: Formation, first_lead: int, seed: int) -> list[Turn]:
    """The rotation's turns over the Form's events, the migration fixed to the foundation, no foundation pedal."""
    assert formation.tenure is not None, (
        f"the rotation tenure law on formation {formation.name!r}, which states no `tenure`: each turn is drawn from "
        f"the formation's own tenure bound (nvoice_parts.md S4.2) -- give it `tenure: [lo, hi]`")
    events = spun_lead_events(blocks=blocks, migrated=migrated, corun=corun)
    foundation = formation.foundation()
    pedals = {start for start, _b, device in blocks if devices[device].policy == POLICY_PEDAL}
    fixed = {i: foundation for i, bar in enumerate(events) if bar in migrated}
    lead = foundation if blocks[0][0] in migrated else first_lead
    _order, turns = rotation_order(
        exposition=[(blocks[0][0], lead)], events=events, eligible=[formation.index(p) for p in formation.eligible],
        seatable=lambda part, i: not (events[i] in pedals and part == foundation), tenure=formation.tenure,
        rng=random.Random(seed + SEED_FORM_LEAD_SALT), fixed=fixed, co_run=corun)
    return turns


def plan_rotation_schedule(
    *, blocks: Sequence[Block], devices: Mapping[str, DeviceRecipe], contract: str,
    migration: tuple[int, int] | None, corun: tuple[int, int] | None, formation: Formation, first_lead: int,
    seed: int, principal_of: Callable[[int], int], tracer: Tracer,
) -> OwnerSchedule:
    """The `rotation` owner schedule over the device walk's contiguous *blocks* (module docstring)."""
    assert migration is None or admits_migration(contract=contract), (
        f"a migration run {migration} was handed to the owner schedule under the {contract!r} contract, which "
        f"admits no migration (nvoice_parts.md S10.6 item 198); drop it at the break plan")
    moved = migrated_bars(blocks=blocks, devices=devices, migration=migration)
    turns = _lead_turns(blocks=blocks, devices=devices, migrated=moved, corun=corun, formation=formation,
                        first_lead=first_lead, seed=seed)
    first, end = blocks[0][0], blocks[-1][0] + blocks[-1][1]
    starts = [start for start, _o in turns] + [end]
    owners = [owner for (start, owner), nxt in zip(turns, starts[1:]) for _bar in range(start, nxt)]
    bars_of, co_owners = held_corun(bars_of=list(zip(owners, _bar_causes(blocks=blocks, devices=devices,
                                                                        migrated=moved))),
                                    first_bar=first, corun=corun, principal_of=principal_of)
    _assert_turns(bars_of=bars_of, first_bar=first, eligible=[formation.index(p) for p in formation.eligible])
    if end - starts[-2] < MIN_TURN_BARS:
        tracer.trace_decision(f"L2 Owner rotation: the last turn before the close (b{starts[-2]}, part "
                              f"{turns[-1][1]}) is {end - starts[-2]} bar -- the Form's events leave no room")
    return of_bars(first_bar=first, owners=[o for o, _c in bars_of], causes=[c for _o, c in bars_of],
                   co_owners=co_owners)


def _assert_turns(*, bars_of: Sequence[tuple[int, str]], first_bar: int, eligible: Sequence[int]) -> None:
    """`every_part_turn` over the final per-bar leads, a co-run bar breaking the runs and counting for no part."""
    runs: list[Turn] = []
    for i, (owner, cause) in enumerate(bars_of):
        lead: int = -1 if cause == OWNER_CAUSE_SWELL else owner
        if not runs or runs[-1][1] != lead:
            runs.append((first_bar + i, lead))
    assert_every_part_turn(turns=runs, eligible=eligible, body_end=first_bar + len(bars_of))
