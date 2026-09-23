"""tools/plan_census_trade_roles: the owner arithmetic of census items (iv) and (v).

No compose: swap blocks come from HEAD's own recipes (`D.trade`: swap 2, halving at .65), and role maps are
written by hand. The expected roles are worked from production's `swap_roles` and `bass_led_bars`
(planner.device_schedule_owner) by hand (P=4 gives a bass turn of 2; P=2 gives 1). The design's worked examples
(prelude_voices.md sec 3.5) are the first checks. The falsifiers (E007) follow: a period outside 1..8, an empty
block, a sweep over a block that does not trade, a head row that is not the plan's roles, and two periods in one
piece.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_trade_roles as tr  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402

S, B = "soprano", "bass"


def _swap(blocks: list[tuple[int, int, str]], *, total_bars: int,
          contract: str = CONTRACT_SWAP_DIALOGUE) -> list[tr.SwapBlock]:
    return tr.swap_blocks(blocks=blocks, contract=contract, total_bars=total_bars)


def _bars(first: int, last: int) -> frozenset[int]:
    return frozenset(range(first, last + 1))


def _row(rows: list[dict[str, object]], period: int, halving: str) -> dict[str, object]:
    (row,) = [r for r in rows if r["P"] == period and r["halving"] == halving]
    return row


# -- the design's worked examples (sec 3.5) --------------------------------------------------------------------

def check_p4_over_an_8_bar_block_runs_ssssbbss_and_realises_two_in_seven() -> None:
    blocks = _swap([(1, 8, "D.trade")], total_bars=8)
    assert tr.roll(blocks=blocks, period=4, halving=tr.NO_HALVING, migration=None) == dict(
        zip(range(1, 9), [S, S, S, S, B, B, S, S]))
    rows = tr.sweep(blocks=blocks, plan_roles={bar: S for bar in range(1, 9)}, spun=_bars(1, 8), migration=None)
    row = _row(rows, 4, tr.NO_HALVING)
    assert row[tr.WHOLE_PIECE_CHAIN] == {"changes": 2, "pairs": 7, "rate": 0.286}
    assert row[tr.TRADE_ONLY] == row[tr.WHOLE_PIECE_CHAIN]


def check_p4_over_a_6_bar_block_realises_one_in_five() -> None:
    blocks = _swap([(1, 6, "D.trade")], total_bars=6)
    rows = tr.sweep(blocks=blocks, plan_roles={bar: S for bar in range(1, 7)}, spun=_bars(1, 6), migration=None)
    assert _row(rows, 4, tr.NO_HALVING)[tr.WHOLE_PIECE_CHAIN] == {"changes": 1, "pairs": 5, "rate": 0.2}


def check_the_sweep_covers_every_period_and_halving_and_the_range_holds_the_worked_example() -> None:
    blocks = _swap([(1, 8, "D.trade")], total_bars=8)
    rows = tr.sweep(blocks=blocks, plan_roles={bar: S for bar in range(1, 9)}, spun=_bars(1, 8), migration=None)
    assert [(r["P"], r["halving"]) for r in rows] == [(p, h) for p in range(1, 9) for h in (tr.PRESS, tr.NO_HALVING)]
    span = tr.realisable_range(rows)
    assert span is not None and span["min"] <= 0.286 <= span["max"]


# -- the two scopes --------------------------------------------------------------------------------------------

def check_the_whole_piece_chain_resets_at_a_bar_that_is_not_spun() -> None:
    blocks = _swap([(1, 4, "D.trade"), (5, 2, "D.pedal"), (7, 4, "D.trade")], total_bars=12)
    roles = {bar: S for bar in range(1, 11)}
    with_pedal = tr.scope_rates(roles=roles, spun=_bars(1, 4) | _bars(7, 10), blocks=blocks)
    assert with_pedal[tr.WHOLE_PIECE_CHAIN]["pairs"] == 6, "no pair may cross the pedal bars 5-6"
    assert tr.scope_rates(roles=roles, spun=_bars(1, 10), blocks=blocks)[tr.WHOLE_PIECE_CHAIN]["pairs"] == 9


def check_trade_only_excludes_the_pairs_at_block_seams() -> None:
    blocks = _swap([(1, 4, "D.trade"), (5, 4, "D.trade"), (9, 2, "D.solo")], total_bars=14)
    roles = dict(zip(range(1, 11), [S, S, B, S, B, S, S, B, S, S]))
    got = tr.scope_rates(roles=roles, spun=_bars(1, 10), blocks=blocks)
    assert got[tr.WHOLE_PIECE_CHAIN] == {"changes": 6, "pairs": 9, "rate": 0.667}
    assert got[tr.TRADE_ONLY] == {"changes": 4, "pairs": 6, "rate": 0.667}, "seams 4|5 and 8|9 are out"


def check_no_pair_is_no_rate_and_no_range() -> None:
    blocks = _swap([(1, 4, "D.trade")], total_bars=6)
    rows = tr.sweep(blocks=blocks, plan_roles={bar: S for bar in range(1, 5)}, spun=frozenset(), migration=None)
    assert rows[0][tr.WHOLE_PIECE_CHAIN] == {"changes": 0, "pairs": 0, "rate": None}
    assert tr.realisable_range(rows) is None


# -- halving and migration -------------------------------------------------------------------------------------

def check_a_block_spanning_the_press_bar_yields_its_exact_affected_bars() -> None:
    blocks = _swap([(9, 8, "D.trade")], total_bars=20)   # press = round(20 * .65) = 13
    assert blocks[0].press == 13
    assert tr.roll(blocks=blocks, period=None, halving=tr.PRESS, migration=None) == dict(
        zip(range(9, 17), [S, S, B, S, S, B, S, B]))
    assert tr.halving_affected(blocks=blocks, migration=None) == {tr.PRE_MIGRATE: [16], tr.POST_MIGRATE: [16]}


def check_a_migration_run_masks_the_halving_and_flips_only_the_bars_it_changes() -> None:
    blocks = _swap([(9, 8, "D.trade")], total_bars=20)
    assert tr.halving_affected(blocks=blocks, migration=(15, 2)) == {tr.PRE_MIGRATE: [16], tr.POST_MIGRATE: []}
    assert tr.flipped_bars(blocks=blocks, migration=(15, 2)) == [15], "bar 16 already led from the bass"
    assert tr.flipped_bars(blocks=blocks, migration=None) == []


def check_a_fixed_contract_never_trades_so_nothing_is_affected() -> None:
    blocks = _swap([(9, 8, "D.trade")], total_bars=20, contract=CONTRACT_FIXED_LEAPING_BASS)
    assert blocks[0].swap is None
    assert tr.halving_affected(blocks=blocks, migration=(15, 2)) == {tr.PRE_MIGRATE: [], tr.POST_MIGRATE: []}
    assert tr.flipped_bars(blocks=blocks, migration=(15, 2)) == [15, 16]


def check_the_head_row_is_the_plans_schedule() -> None:
    blocks = _swap([(1, 8, "D.trade")], total_bars=8)   # press = round(8 * .65) = 5
    plan = dict(zip(range(1, 9), [S, S, B, S, S, B, S, B]))
    assert tr.head_row(blocks=blocks, plan_roles=plan, migration=None) == {
        "P": 2, "halving": tr.PRESS, "equals_plan": True, "bars_checked": 8}


# -- falsifiers ------------------------------------------------------------------------------------------------

def check_a_head_row_that_is_not_the_plans_roles_is_refused() -> None:
    blocks = _swap([(1, 8, "D.trade")], total_bars=8)
    plan = dict(zip(range(1, 9), [S, S, B, S, S, B, S, S]))
    with pytest.raises(AssertionError, match=r"P=2/press row is not the plan's roles.*8: \('bass', 'soprano'\)"):
        tr.head_row(blocks=blocks, plan_roles=plan, migration=None)


@pytest.mark.parametrize("period", [0, 9, -2, True])
def check_a_period_outside_1_to_8_is_refused(period: int) -> None:
    with pytest.raises(AssertionError, match="outside the census's P in 1..8"):
        tr.roll(blocks=_swap([(1, 4, "D.trade")], total_bars=6), period=period, halving=tr.PRESS, migration=None)


def check_an_unknown_halving_is_refused() -> None:
    with pytest.raises(AssertionError, match="halving 'late' is not one of"):
        tr.roll(blocks=_swap([(1, 4, "D.trade")], total_bars=6), period=2, halving="late", migration=None)


def check_an_empty_block_is_refused() -> None:
    empty = [tr.SwapBlock(start=3, bars=0, device="D.trade", swap=2, press=None)]
    with pytest.raises(AssertionError, match="is empty"):
        tr.roll(blocks=empty, period=2, halving=tr.PRESS, migration=None)


def check_a_sweep_where_nothing_trades_is_refused() -> None:
    fixed = _swap([(1, 4, "D.trade")], total_bars=6, contract=CONTRACT_FIXED_LEAPING_BASS)
    for blocks in (fixed, []):
        with pytest.raises(AssertionError, match="applies only where the contract trades"):
            tr.sweep(blocks=blocks, plan_roles={bar: S for bar in range(1, 5)}, spun=_bars(1, 4), migration=None)


def check_two_periods_in_one_piece_are_refused() -> None:
    blocks = [tr.SwapBlock(start=1, bars=4, device="D.trade", swap=2, press=None),
              tr.SwapBlock(start=5, bars=4, device="D.trade", swap=3, press=None)]
    with pytest.raises(AssertionError, match=r"one swap period per piece, got \[2, 3\]"):
        tr.head_row(blocks=blocks, plan_roles={bar: S for bar in range(1, 9)}, migration=None)


def check_role_maps_over_different_bars_are_refused() -> None:
    with pytest.raises(AssertionError, match=r"different bars \[3\]"):
        tr.differing({1: S, 2: S}, {1: S, 2: B, 3: S})
