"""tools/plan_census_trade: the two census Items (iv) `halving.yaml` and (v) `trade_clock.yaml`, and the (v) stop.

No compose. Blocks and figuration spans are hand-built with dto_builders. Each fixture span carries the lead role
HEAD's schedule gives its bar (`nvoice_plan_blocks.planned_roles`) and a spun cell, except on a pedal, so the
fixture passes the self-checks. The expected rows are worked by hand from `swap_roles` (block 9-16 of a
20-bar piece, press 13: SSBSSBSB with the halving, SSBSSBSS without). Falsifiers (E007):
- a block list that fails self-check (c);
- a stop with no trading plan of its genre, and another genre's trading plan joining its denominator;
- a malformed referent block.
A referent whose median is edited flips `fires`, which proves the verdict follows the data. The stop RULE token
is the census CLI's to check (census_nvoice_plans_test), since the CLI is the one reader of the registration.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_blocks as blk  # noqa: E402
import plan_census_trade as pct  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402
from common.domain import FigurationSpec, GestureCell  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.device_schedule_geometry import recipes  # noqa: E402

S, B = "soprano", "bass"
_PART_OF: dict[str, int] = {S: 0, B: 1}   # the lead PART each census role word names on the default binding
CELL = GestureCell(intervals=(1, -1), durations=(Fraction(1, 8),) * 3)
PRESS_PIECE = [(1, 8, "D.solo"), (9, 8, "D.trade")]      # 20 bars: press = round(20 * .65) = 13
REFERENT = {"q10": 0.09, "median": 0.32, "q90": 0.65}
GENRE = "prelude"   # a row label the stop filters on, never resolved against data/genres
HEAD = blk.head_clock(devices=recipes().devices)


def _spans(blocks: list[tuple[int, int, str]], *, total_bars: int, contract: str = CONTRACT_SWAP_DIALOGUE,
           migration: tuple[int, int] | None = None) -> list[FigurationSpec]:
    head = blk.planned_roles(blocks=blocks, contract=contract, total_bars=total_bars, migration=migration,
                             clock=HEAD)
    return [replace(a_figuration_spec(start_bar=bar, bars=1, lead_part=_PART_OF[head.get(bar, S)]),
                    spun_cell=None if device == "D.pedal" else CELL)
            for start, bars, device in blocks for bar in range(start, start + bars)]


def _trade(blocks: list[tuple[int, int, str]], *, total_bars: int, contract: str = CONTRACT_SWAP_DIALOGUE,
           migration: tuple[int, int] | None = None, spans: list[FigurationSpec] | None = None) -> pct.Trade:
    return pct.trade_inputs(blocks=blocks, contract=contract, total_bars=total_bars, migration=migration, clock=HEAD,
                            figurations=spans if spans is not None else _spans(
                                blocks, total_bars=total_bars, contract=contract, migration=migration))


def _referent(**edit: object) -> dict[str, float]:
    """A referent block as the registration writes it, with `edit` applied, read by the module's own reader."""
    return pct.referent_of({**REFERENT, "as_written": ".09/.32/.65", **edit}, where="fixture")


def _stop_row(seed: int, span: dict[str, float] | None, *, trades: bool = True,
              genre: str = GENRE) -> dict[str, object]:
    return {"genre": genre, "seed": seed, "trades": trades, "realisable_range": span}


STOP_ROWS = [_stop_row(1, {"min": 0.1, "max": 0.3}), _stop_row(2, {"min": 0.05, "max": 0.7}), _stop_row(3, None),
             _stop_row(4, None, trades=False)]


# -- (iv) halving.yaml -----------------------------------------------------------------------------------------

def check_a_block_spanning_the_press_is_counted_before_and_after_the_migration() -> None:
    row = pct.halving_row(_trade(PRESS_PIECE, total_bars=20, migration=(15, 2)))
    assert row == {"contract": CONTRACT_SWAP_DIALOGUE, "contract_fixed": False, "total_bars": 20, "press_bar": 13,
                   "sub_blocks": [{"start": 9, "bars": 8, "device": "D.trade", "contains_press": True}],
                   "affected": {"pre_migrate": [16], "post_migrate": []},
                   "counts": {"pre_migrate": 1, "post_migrate": 0}}


def check_a_block_wholly_before_the_press_is_not_affected() -> None:
    row = pct.halving_row(_trade([(1, 6, "D.trade"), (7, 10, "D.solo")], total_bars=20))
    assert row["sub_blocks"] == [{"start": 1, "bars": 6, "device": "D.trade", "contains_press": False}]
    assert row["counts"] == {"pre_migrate": 0, "post_migrate": 0}


def check_a_block_list_that_fails_self_check_c_is_refused() -> None:
    spans = _spans(PRESS_PIECE, total_bars=20)
    spans[10] = replace(spans[10], lead_part=_PART_OF[S])    # bar 11 is HEAD's first bass turn
    with pytest.raises(AssertionError, match=r"verify_blocks \(c\).*11: \('bass', 'soprano'\)"):
        _trade(PRESS_PIECE, total_bars=20, spans=spans)


# -- (v) trade_clock.yaml --------------------------------------------------------------------------------------

def check_the_trade_clock_row_states_the_migration_the_head_row_and_the_realised_rate() -> None:
    row = pct.trade_clock_row(_trade(PRESS_PIECE, total_bars=20, migration=(15, 2)))
    assert row["trades"] is True and row["contract_fixed"] is False
    assert row["sub_blocks"] == [{"start": 9, "bars": 8, "device": "D.trade", "swap": 2}]
    assert row["merged_grounds"] == [{"start": 9, "bars": 8}]
    assert row["migration"] == {"bar": 15, "run": 2, "in_swap_ground": True, "flipped_bars": [15]}
    assert row["head_row"] == {"P": 2, "halving": "press", "equals_plan": True, "bars_checked": 8}
    # the plan's roles: 1-10 S, 11 B, 12-13 S, 14-16 B (16 by the halving, 15 by the migration)
    assert row["realised"] == {"whole_piece_chain": {"changes": 3, "pairs": 15, "rate": 0.2},
                               "trade_only": {"changes": 3, "pairs": 7, "rate": 0.429}}
    assert len(row["rates"]) == 16
    span = row["realisable_range"]
    assert span is not None and span["min"] <= 0.2 <= span["max"]
    yaml.safe_dump(row)


def check_a_fixed_contract_reports_the_migration_and_no_sweep() -> None:
    t = _trade([(1, 8, "D.trade")], total_bars=10, contract=CONTRACT_FIXED_LEAPING_BASS, migration=(3, 2))
    row = pct.trade_clock_row(t)
    assert (row["trades"], row["contract_fixed"], row["rates"], row["realisable_range"], row["head_row"]) == (
        False, True, [], None, None)
    assert row["migration"] == {"bar": 3, "run": 2, "in_swap_ground": True, "flipped_bars": [3, 4]}
    assert pct.halving_row(t)["counts"] == {"pre_migrate": 0, "post_migrate": 0}


def check_a_plan_with_no_swap_block_neither_trades_nor_fixes() -> None:
    t = _trade([(1, 4, "D.solo")], total_bars=6)
    assert (pct.trade_clock_row(t)["contract_fixed"], pct.trade_clock_row(t)["trades"]) == (None, False)
    assert pct.trade_clock_row(t)["migration"] == {"bar": None, "run": None, "in_swap_ground": None,
                                                   "flipped_bars": []}
    assert pct.halving_row(t)["press_bar"] is None


def check_a_plan_that_is_not_a_finished_device_schedule_one_gives_no_row() -> None:
    def read(model: str, stage: str) -> PlanRead:
        return PlanRead(genre="fixture", seed=1, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                        scoring=None, model=get_model(model), pair=None, plan=a_plan(), trace=())
    for item in pct.ITEMS:
        assert item.measure(read("imitative", DONE)) == [] and item.measure(read("device_schedule", "plan")) == []
    assert [item.artefact for item in pct.ITEMS] == ["halving.yaml", "trade_clock.yaml"]


# -- summaries and the (v) stop --------------------------------------------------------------------------------

def check_the_summaries_count_per_genre() -> None:
    trading = {"genre": "prelude", "seed": 1, **pct.trade_clock_row(_trade(PRESS_PIECE, total_bars=20,
                                                                           migration=(15, 2)))}
    fixed = {"genre": "toccata_prelude", "seed": 1, **pct.trade_clock_row(_trade(
        [(1, 8, "D.trade")], total_bars=10, contract=CONTRACT_FIXED_LEAPING_BASS, migration=(3, 2)))}
    got = pct.summarise_trade_clock([trading, fixed])
    assert got["by_genre"]["prelude"] == {"plans": 1, "trading": 1, "head_rows_equal_plan": 1, "migrations_drawn": 1,
                                          "migrations_in_swap_ground": 1, "plans_with_flipped_bars": 1,
                                          "flipped_bars": 1}
    assert got["by_genre"]["toccata_prelude"]["trading"] == 0 and list(got) == ["by_genre"]
    assert pct.trade_clock_stop([trading, fixed], referent=REFERENT, genre=GENRE)["plans_trading"] == 1
    halving = pct.summarise_halving([{"genre": "prelude", "seed": 1, **pct.halving_row(
        _trade(PRESS_PIECE, total_bars=20, migration=(15, 2)))}])
    assert halving == {"by_genre": {"prelude": {"plans": 1, "contract_fixed": 0,
                                                "plans_affected": {"pre_migrate": 1, "post_migrate": 0},
                                                "affected_bars": {"pre_migrate": 1, "post_migrate": 0}}}}
    yaml.safe_dump(got)


def check_the_stop_fires_when_the_median_is_outside_on_more_than_half() -> None:
    got = pct.trade_clock_stop(STOP_ROWS, referent=REFERENT, genre=GENRE)
    assert (got["plans_trading"], got["median_outside_count"], got["fires"]) == (3, 2, True)
    assert (got["q10_covered_count"], got["q90_covered_count"]) == (1, 1)
    assert [r["seed"] for r in got["median_outside"]] == [1, 3], "a plan realising no rate covers nothing"


def check_exactly_half_outside_does_not_fire() -> None:
    got = pct.trade_clock_stop(STOP_ROWS[:2], referent=REFERENT, genre=GENRE)
    assert (got["plans_trading"], got["median_outside_count"], got["fires"]) == (2, 1, False)


def check_the_verdict_follows_the_registered_median() -> None:
    pinned = _referent()
    assert pinned == REFERENT and pct.trade_clock_stop(STOP_ROWS, referent=pinned, genre=GENRE)["fires"] is True
    moved = _referent(median=0.2)
    assert moved["median"] == 0.2
    assert pct.trade_clock_stop(STOP_ROWS, referent=moved, genre=GENRE)["fires"] is False, (
        "seed 1's [.1, .3] now covers it")


def check_another_genres_trading_plan_never_joins_the_stop() -> None:
    """The registration's population is the referent genre's trading plans: a trading plan of another genre,
    outside the median on every seed, neither counts nor tips the verdict."""
    other = [_stop_row(seed, {"min": 0.5, "max": 0.6}, genre="another") for seed in (5, 6, 7, 8)]
    got = pct.trade_clock_stop(STOP_ROWS[:2] + other, referent=REFERENT, genre=GENRE)
    assert (got["genre"], got["plans_trading"], got["median_outside_count"], got["fires"]) == (GENRE, 2, 1, False)
    with pytest.raises(AssertionError, match="no 'another' plan trades"):
        pct.trade_clock_stop(STOP_ROWS, referent=REFERENT, genre="another")


def check_a_stop_with_no_trading_plan_is_refused() -> None:
    with pytest.raises(AssertionError, match=f"no {GENRE!r} plan trades"):
        pct.trade_clock_stop([_stop_row(1, None, trades=False)], referent=REFERENT, genre=GENRE)


@pytest.mark.parametrize(("edit", "message"), [
    ({"median": ".32"}, "must be a number"),
    ({"median": True}, "must be a number"),
    ({"q75": 0.5}, r"unknown keys \['q75'\]"),
    ({"median": 0.7}, "is not ordered"),
    ({"as_written": ""}, "must be non-empty text"),
])
def check_a_malformed_referent_is_refused(edit: dict[str, object], message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        _referent(**edit)


def check_a_referent_that_is_not_a_block_or_lacks_a_quantile_is_refused() -> None:
    with pytest.raises(AssertionError, match="expected a mapping"):
        pct.referent_of(0.32, where="fixture")
    with pytest.raises(AssertionError, match=r"missing keys \['q90'\]"):
        pct.referent_of({"q10": 0.09, "median": 0.32, "as_written": "x"}, where="fixture")


# -- the design values the registration quotes, staged beside the census's numbers ---------------------------

def _rate_row(seed: int, realised: float | None, press_rates: dict[int, float | None], *, trades: bool = True,
              genre: str = GENRE) -> dict[str, object]:
    rates = [{"P": p, "halving": halving, "whole_piece_chain": {"rate": rate if halving == "press" else 0.99}}
             for p, rate in press_rates.items() for halving in ("press", "none")]
    return {"genre": genre, "seed": seed, "trades": trades, "rates": rates,
            "realised": {"whole_piece_chain": {"rate": realised}}}


def check_the_design_comparison_reads_the_referent_genres_trading_plans_only() -> None:
    rows = [_rate_row(1, 0.2, {1: 0.5, 2: 0.3}), _rate_row(2, 0.4, {1: 0.7, 2: None}),
            _rate_row(3, 0.9, {1: 0.9}, trades=False), _rate_row(4, 0.9, {1: 0.9}, genre="another")]
    got = pct.design_comparison(rows, genre=GENRE)
    assert got["plans_trading"] == 2
    assert got["realised_whole_piece_chain"]["by_seed"] == {1: 0.2, 2: 0.4}
    assert got["realised_whole_piece_chain"]["q10_50_90"] == [0.22, 0.3, 0.38]
    by_period = got["press_whole_piece_chain_median_by_period"]
    assert by_period[1] == 0.6 and by_period[2] == 0.3, "the press re-roll only; a None rate is not a zero"
    assert by_period[8] is None, "a period no trading plan realises reads None, never 0"
