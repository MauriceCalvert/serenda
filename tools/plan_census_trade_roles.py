"""plan_census_trade_roles -- the owner arithmetic of census items (iv) and (v): which voice leads each bar of
a plan's swap blocks under a period, a halving and a migration, and the owner-change rate that gives.

prelude_voices.md sec 10 S0 (iv) counts the bars the press-bar halving changes; (v) asks what per-piece
owner-change rate each period P in 1..8 REALISES over the seed's actual trade blocks and migration run. Sec 3.5
says why that is not the nominal 2/(P+b(P)): every block restarts on the top voice, the last turn is cut at the
block's end, and the migration overrides roles. Nothing here restates HEAD's schedule. A block's roles are
`nvoice_plan_blocks.block_roles`, which is production's own `swap_roles` followed by the migration run
(`migrated`, planner.device_schedule_owner). Its bass turn is `bass_led_bars` at the ratio of the CLOCK the caller
hands (`nvoice_plan_blocks.CensusClock`, one value threaded through `swap_blocks`, `roll` and every function that
rolls): the N=2 census hands `head_clock`, whose ratio is TWO_VOICE_UPPER_LOWER_RATIO (registration token
`two_voice_upper_lower`, build plan R7), and S2.1's N=3 measurement (`nvoice_s2_clock`) the N=3 law's 1.60 with no
halving. A sweep changes only the period it hands over.

THE RATE (registration `definitions.rate_scope`, build plan R6). Both scopes are staged:
- `whole_piece_chain` applies sec 3.5's clock to plan owners. A change is an adjacent pair of SPUN bars whose
  lead roles differ; a spun bar is one inside a figuration span carrying a `spun_cell`. The chain resets at any
  bar that is not spun: a pedal, a cadence, or a bar outside the body.
- `trade_only` makes the same count over pairs INSIDE one swap sub-block, so a pair across a block seam is out.
A rate is changes / pairs, written to `texture_grammar_stats.SHARE_PLACES` like every S0 share. With no pair
the rate is None, never 0.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from composition_model.device_schedule_geometry import recipes
from device_schedule.device_schedule_contract import swap_period
from nvoice_plan_blocks import Block, CensusClock, block_roles
from planner.device_schedule_owner import press_bar
from texture_grammar_stats import SHARE_PLACES

PERIODS = range(1, 9)                            # sec 10 S0 (v): "each P in 1..8"
PRESS, NO_HALVING = "press", "none"              # the period halves from the piece's press bar, or never
HALVINGS = (PRESS, NO_HALVING)
WHOLE_PIECE_CHAIN, TRADE_ONLY = "whole_piece_chain", "trade_only"
RATE_SCOPES = (WHOLE_PIECE_CHAIN, TRADE_ONLY)    # the tokens registration definitions.rate_scope may name
PRE_MIGRATE, POST_MIGRATE = "pre_migrate", "post_migrate"
HALVING_ROLES = (PRE_MIGRATE, POST_MIGRATE)      # the tokens registration definitions.halving_roles may name
TURN_RATIOS = ("two_voice_upper_lower",)         # definitions.turn_ratio: HEAD's `bass_led_bars`, the only one

Migration = tuple[int, int] | None               # BreakPlan.migration: (first bar, run), or none drawn


@dataclass(frozen=True)
class SwapBlock:
    start: int
    bars: int
    device: str
    swap: int | None     # HEAD's period under the piece's contract; None = the contract fixes the division
    press: int | None    # the piece's press bar under the clock's halving (HEAD's press_bar); None = it never halves


def swap_blocks(*, blocks: Sequence[Block], contract: str, total_bars: int, clock: CensusClock) -> list[SwapBlock]:
    """The blocks whose recipe trades (it has a swap period), each with HEAD's period and the press bar of
    *clock*'s halving (None under a clock that never halves)."""
    picked = [(start, bars, device, recipes().device(device)) for start, bars, device in blocks]
    return [SwapBlock(start=start, bars=bars, device=device,
                      swap=swap_period(contract=contract, recipe_swap=recipe.swap_period_bars),
                      press=press_bar(halves_at=clock.halves_at, total_bars=total_bars))
            for start, bars, device, recipe in picked if recipe.swap_period_bars is not None]


def roll(*, blocks: Sequence[SwapBlock], period: int | None, halving: str, migration: Migration,
         clock: CensusClock) -> dict[int, str]:
    """bar -> lead role over *blocks*, at *clock*'s ratio and key. Each block restarts on the soprano, as
    `plan_owner_schedule` does. Its period is *period*, or each block's own HEAD period when that is None; a fixed
    contract's None is kept, so such a block never trades. The period halves from the block's press bar, or never.
    The roles are then migrated (*migration* None gives the pre-migrate roles)."""
    assert period is None or (type(period) is int and period in PERIODS), (
        f"roll: period {period!r} is outside the census's P in {PERIODS.start}..{PERIODS.stop - 1}")
    assert halving in HALVINGS, f"roll: halving {halving!r} is not one of {HALVINGS}"
    out: dict[int, str] = {}
    for b in blocks:
        swap = b.swap if period is None or b.swap is None else period
        out.update(zip(range(b.start, b.start + b.bars), block_roles(
            start=b.start, bars=b.bars, swap=swap, halve_from=b.press if halving == PRESS else None,
            migration=migration, clock=clock)))
    return out


def differing(a: Mapping[int, str], b: Mapping[int, str]) -> list[int]:
    """The bars two role maps over the same bars disagree on."""
    assert a.keys() == b.keys(), f"differing: role maps over different bars {sorted(a.keys() ^ b.keys())}"
    return sorted(bar for bar in a if a[bar] != b[bar])


def halving_affected(*, blocks: Sequence[SwapBlock], migration: Migration,
                     clock: CensusClock) -> dict[str, list[int]]:
    """(iv): the bars HEAD's press-bar halving changes. Each map is rolled with and without the halving, and
    they are compared before the migration and after it (registration `definitions.halving_roles`, R5)."""
    return {scope: differing(*(roll(blocks=blocks, period=None, halving=h, migration=m, clock=clock)
                               for h in HALVINGS))
            for scope, m in ((PRE_MIGRATE, None), (POST_MIGRATE, migration))}


def flipped_bars(*, blocks: Sequence[SwapBlock], migration: Migration, clock: CensusClock) -> list[int]:
    """(v): the bars the migration ACTUALLY flips in HEAD's schedule. A bar its run covers that already led
    from the bass is not one."""
    return differing(roll(blocks=blocks, period=None, halving=PRESS, migration=None, clock=clock),
                     roll(blocks=blocks, period=None, halving=PRESS, migration=migration, clock=clock))


def scope_rates(*, roles: Mapping[int, str], spun: frozenset[int],
                blocks: Sequence[SwapBlock]) -> dict[str, dict[str, object]]:
    """The owner-change rate of *roles* under both R6 scopes."""
    chain = [(bar, bar + 1) for bar in sorted(spun) if bar + 1 in spun]
    inside = [(bar, bar + 1) for b in blocks for bar in range(b.start, b.start + b.bars - 1)
              if bar in spun and bar + 1 in spun]
    return {WHOLE_PIECE_CHAIN: _rate(roles=roles, pairs=chain), TRADE_ONLY: _rate(roles=roles, pairs=inside)}


def _rate(*, roles: Mapping[int, str], pairs: Sequence[tuple[int, int]]) -> dict[str, object]:
    changes = sum(roles[a] != roles[b] for a, b in pairs)
    return {"changes": changes, "pairs": len(pairs),
            "rate": round(changes / len(pairs), SHARE_PLACES) if pairs else None}


def sweep(*, blocks: Sequence[SwapBlock], plan_roles: Mapping[int, str], spun: frozenset[int],
          migration: Migration, clock: CensusClock) -> list[dict[str, object]]:
    """The (v) table. For every P and halving the swap blocks are re-rolled at *clock* and migrated; every
    other bar keeps the plan's own lead role."""
    assert blocks and all(b.swap is not None for b in blocks), (
        f"sweep: the P sweep applies only where the contract trades; got swap blocks "
        f"{[(b.start, b.bars, b.swap) for b in blocks]}")
    return [{"P": p, "halving": h, **scope_rates(
        roles={**plan_roles, **roll(blocks=blocks, period=p, halving=h, migration=migration, clock=clock)},
        spun=spun, blocks=blocks)} for p in PERIODS for h in HALVINGS]


def realisable_range(rows: Sequence[Mapping[str, object]]) -> dict[str, object] | None:
    """[min, max] of the whole_piece_chain rate over the sweep rows that have a pair; None when none has."""
    rates = [rate for row in rows if (rate := _scope(row, WHOLE_PIECE_CHAIN)["rate"]) is not None]
    return {"min": min(rates), "max": max(rates)} if rates else None


def _scope(row: Mapping[str, object], scope: str) -> Mapping[str, object]:
    got = row[scope]
    assert isinstance(got, dict), f"a sweep row's {scope} must be a mapping, got {got!r}"
    return got


def head_row(*, blocks: Sequence[SwapBlock], plan_roles: Mapping[int, str], migration: Migration,
             clock: CensusClock) -> dict[str, object]:
    """The sweep row at HEAD's own period with the press halving IS the plan's schedule. It is ASSERTED
    bar for bar: this is the P=2/press equality, which is build plan sec 2.4 self-check (c) seen from the
    sweep."""
    period = one((b.swap for b in blocks), what="swap period")
    rolled = roll(blocks=blocks, period=period, halving=PRESS, migration=migration, clock=clock)
    wrong = {bar: (role, plan_roles.get(bar)) for bar, role in sorted(rolled.items()) if plan_roles.get(bar) != role}
    assert not wrong, f"head_row: the P={period}/{PRESS} row is not the plan's roles, bar -> (row, plan): {wrong}"
    return {"P": period, "halving": PRESS, "equals_plan": True, "bars_checked": len(rolled)}


def one(values: Iterable[int | None], *, what: str) -> int | None:
    """The piece's single value of *what* over its swap blocks, or None when there is no swap block. The corpus
    fixes one exchange period per piece and halves it once (press_bar's docstring), and each census row states
    one of each. Two distinct values would make that row false, so they stop the census."""
    got = set(values)
    assert len(got) <= 1, f"one {what} per piece, got {sorted(got, key=repr)}; the census row states one"
    return next(iter(got), None)
