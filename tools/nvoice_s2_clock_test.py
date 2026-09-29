"""tools/nvoice_s2_clock: S2.1's N=3 clock measurement -- its registration, the rate checks, the draw, the two maps,
the decision and the wiring on one real plan.

Every registration fixture is a TEMP COPY of the live `s2_clock/preregistration.yaml` with one edit, so a fixture
cannot drift from the file it stands for; its referent is the live staged clock. No genre is named here (M010):
the wiring test plans the registration's own. Falsifiers (E007), each REFUSED:
- a rate outside [0, 1] -- the S2 build plan wrote (0, 1], and the session's decision (2026-09-25) admits 0, a
  faithful Bach rate: 0.0 is ACCEPTED and named `no_outer_owner_change`, never refused, excluded or divided by;
- a period table naming a P outside 1..8, or missing one;
- the tool's N=3 clock handed to an N=2 call that proves a HEAD plan (its halving is not the swap recipe's);
- a registration whose law disagrees with the staged data or the law's key, a halving registered at all, a staged
  late-shortening verdict that is supported (an N=3 halving no design states), a token the tool does not implement,
  a malformed or traversing path (a `.` or empty component too), one reading named twice, a threshold that is no
  count of the seeds;
- a staged reading row whose rate is not its own changes / pairs;
- a seed whose contract never trades (its rate would not move with P, and would 'match' every draw).
A tie is decided on the drawn rate's exact DECIMAL, never its binary float: a midpoint that is not exact in binary
still goes to the smaller P.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path
from typing import Callable

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_blocks as blk  # noqa: E402
import nvoice_preregistration as pre  # noqa: E402
import nvoice_s2_clock as clk  # noqa: E402
import plan_census_trade as pct  # noqa: E402
import plan_census_trade_roles as tr  # noqa: E402
from axis_draw.axis_streams import axis_rng  # noqa: E402
from common.constants import SEED_AXIS_OWNER_PERIOD_SALT  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402
from composition_model.device_schedule_geometry import recipes  # noqa: E402
from nvoice_plan_read import DONE, plan_read  # noqa: E402

Edit = Callable[[dict], None]
HEAD = blk.head_clock(devices=recipes().devices)
N3 = dataclasses.replace(HEAD, ratio=1.6, halves_at=None)
PERIODS = tuple(range(1, 9))


def _live() -> dict:
    return yaml.safe_load((clk.DEFAULT_TOPIC / pre.REGISTRATION_FILE).read_text(encoding="utf-8"))


def _topic(tmp_path: Path, edit: Edit | None = None) -> Path:
    raw = _live()
    if edit is not None:
        edit(raw)
    (tmp_path / pre.REGISTRATION_FILE).write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    return tmp_path


def _set(path: str, value: object) -> Edit:
    """An edit setting the dotted `path` (`law.ratio`) to `value`."""
    *head, last = path.split(".")

    def edit(raw: dict) -> None:
        for key in head:
            raw = raw[key]
        raw[last] = value
    return edit


def _table(**rates: Fraction | None) -> dict[int, Fraction | None]:
    """A full P table, every P at 1/2 unless `p<P>=` says otherwise."""
    return {p: rates.get(f"p{p}", Fraction(1, 2)) for p in PERIODS}


# --- rates: [0, 1], zero admitted and named -----------------------------------------------------------------------

@pytest.mark.parametrize("rate", [0.0, 0, 0.12, 1.0])
def check_a_rate_on_zero_to_one_is_admitted(rate: float) -> None:
    assert clk.checked_rate(rate=rate, where="fixture") == float(rate)


@pytest.mark.parametrize("rate", [-0.01, 1.01, True, "0.5", None])
def check_a_rate_outside_zero_to_one_is_refused(rate: object) -> None:
    with pytest.raises(AssertionError, match=r"fixture: rate .* is outside \[0, 1\]"):
        clk.checked_rate(rate=rate, where="fixture")


def check_a_zero_rate_is_the_named_no_outer_owner_change_case() -> None:
    assert clk.rate_case(rate=0.0) == clk.NO_OUTER_OWNER_CHANGE and clk.rate_case(rate=0.25) == clk.TRADING
    with pytest.raises(AssertionError, match="outside"):
        clk.rate_case(rate=-0.5)


def check_a_zero_rate_maps_by_the_nearest_rule_with_no_division() -> None:
    """A drawn 0 goes to the P whose rate lies nearest 0 (both maps), never a sentinel and never refused."""
    assert clk.matched_period(rate=0.0, realised=_table(p6=Fraction(1, 10), p7=Fraction(1, 12),
                                                        p8=Fraction(1, 12))) == 7
    nominal = clk.nominal_rates(clock=N3)
    assert clk.nominal_period(rate=0.0, clock=N3) == min(PERIODS, key=lambda p: (nominal[p], p))


# --- the draw -------------------------------------------------------------------------------------------------------

def check_the_draw_is_inverse_cdf_over_the_rows_ascending_and_unweighted() -> None:
    rows = (0.5, 0.0, 0.25, 0.0)          # ascending 0, 0, .25, .5: each row a quarter of the mass
    assert [clk.draw(rates=rows, u=u) for u in (0.0, 0.49, 0.5, 0.74, 0.75, 0.999)] == [0.0, 0.0, 0.25, 0.25, 0.5, 0.5]


def check_a_draw_over_no_row_or_a_bad_row_is_refused() -> None:
    with pytest.raises(AssertionError, match="no row has nothing to draw"):
        clk.draw(rates=(), u=0.5)
    with pytest.raises(AssertionError, match="outside"):
        clk.draw(rates=(0.2, 1.5), u=0.5)


# --- the two maps -------------------------------------------------------------------------------------------------

def check_matching_takes_the_nearest_realised_rate_and_the_smaller_period_on_a_tie() -> None:
    table = _table(p2=Fraction(2, 5), p3=Fraction(3, 10), p4=Fraction(1, 5))
    assert clk.matched_period(rate=0.31, realised=table) == 3
    assert clk.matched_period(rate=0.25, realised=table) == 3, "3/10 and 1/5 are equally near .25: the smaller P"
    assert clk.matched_period(rate=0.9, realised=table) == 1, "every other P realises 1/2: the smaller P wins the tie"


@pytest.mark.parametrize(("rate", "table", "smaller"), [
    (0.35, _table(p2=Fraction(2, 5), p3=Fraction(3, 10)), 2),
    (0.3, {1: Fraction(7, 20), 2: Fraction(1, 4)} | {p: Fraction(1, 2) for p in range(3, 9)}, 1),
])
def check_a_tie_is_decided_on_the_exact_decimal_never_the_binary_float(rate: float, table: dict[int, Fraction | None],
                                                                        smaller: int) -> None:
    """.35 and .3 are not exact in binary: their float lies a hair off the midpoint, and would pick the larger P."""
    assert clk.exact_rate(rate=rate, where="fixture") == Fraction(str(rate)) != Fraction(rate)
    assert clk.matched_period(rate=rate, realised=table) == smaller


def check_a_period_that_realises_no_pair_is_never_matched() -> None:
    table = {p: None for p in PERIODS} | {5: Fraction(9, 10)}
    assert clk.matched_period(rate=0.0, realised=table) == 5
    with pytest.raises(AssertionError, match="no period realises a pair"):
        clk.matched_period(rate=0.3, realised={p: None for p in PERIODS})


@pytest.mark.parametrize("table", [_table() | {9: Fraction(1, 3)}, _table() | {0: Fraction(1, 3)},
                                   {p: Fraction(1, 3) for p in PERIODS if p != 8}])
def check_a_period_table_outside_one_to_eight_is_refused(table: dict[int, Fraction | None]) -> None:
    with pytest.raises(AssertionError, match=r"the clock's P is exactly 1\.\.8"):
        clk.matched_period(rate=0.3, realised=table)


def check_nominal_rates_are_two_changes_per_role_cycle() -> None:
    """sec 3.5's arithmetic at HEAD's ratio (P=4 gives a bass turn of 2: 2/6) and at the N=3 law's 1.60 (P=3 gives
    2, role period 5: 2/5, where HEAD's gives 1: 2/4)."""
    assert clk.nominal_rates(clock=HEAD)[4] == Fraction(1, 3) and clk.nominal_rates(clock=HEAD)[3] == Fraction(1, 2)
    assert clk.nominal_rates(clock=N3)[3] == Fraction(2, 5)
    assert clk.nominal_period(rate=0.4, clock=N3) == 3 and clk.nominal_period(rate=0.4, clock=HEAD) == 4


# --- the N=3 clock never proves an N=2 plan, and never measures a seed that does not trade -----------------------

def check_the_n3_clock_is_refused_by_an_n2_call(tmp_path: Path) -> None:
    """MUST-REJECT (S2.1): the tool re-rolls blocks under the N=3 clock, but a call that proves a HEAD plan refuses
    it -- its halving (None) disagrees with the swap recipe's."""
    n3 = clk.registration(topic=_topic(tmp_path)).clock
    with pytest.raises(AssertionError, match=r"planned_roles: an N=2 call proves a HEAD plan.*'halves_at': \(None"):
        blk.planned_roles(blocks=[(1, 6, "D.trade")], contract=CONTRACT_SWAP_DIALOGUE, total_bars=8, migration=None,
                          clock=n3)


def _trade(*, blocks: tuple[tuple[int, int, str], ...], contract: str) -> pct.Trade:
    # Every bar led by the first part, in the census's word for it (the default binding's label).
    return pct.Trade(blocks=blocks, swap=(), roles={bar: blk.LEAD_LABELS[0] for bar in range(1, 9)},
                     spun=frozenset(range(1, 9)), contract=contract, total_bars=8, migration=None, clock=HEAD)


@pytest.mark.parametrize(("blocks", "contract"), [(((1, 6, "D.trade"),), CONTRACT_FIXED_LEAPING_BASS),
                                                  ((), CONTRACT_SWAP_DIALOGUE)])
def check_a_seed_whose_contract_never_trades_is_refused(blocks: tuple[tuple[int, int, str], ...],
                                                        contract: str) -> None:
    """A fixed division (swap None) or no swap block at all: its realised rate is one number at every P, so it would
    'match' every draw at P=1 and count as realisable. Census (v)'s sweep refuses it."""
    with pytest.raises(AssertionError, match="applies only where the contract trades"):
        clk.period_rates(t=_trade(blocks=blocks, contract=contract), clock=N3)


def check_a_trading_seed_is_rerolled_at_every_period_with_no_press_bar() -> None:
    swap, by_period = clk.period_rates(t=_trade(blocks=((1, 8, "D.trade"),), contract=CONTRACT_SWAP_DIALOGUE),
                                       clock=N3)
    assert [b.press for b in swap] == [None] and sorted(by_period) == list(PERIODS)
    assert all(set(rates) == set(tr.RATE_SCOPES) for rates in by_period.values())


# --- the registration -------------------------------------------------------------------------------------------

def check_a_temp_copy_of_the_live_registration_reads(tmp_path: Path) -> None:
    reg = clk.registration(topic=_topic(tmp_path))
    assert reg.clock.halves_at is None and reg.clock.coprime == HEAD.coprime and reg.clock.ratio != HEAD.ratio
    assert reg.decision.name != reg.beside.name and reg.decision.rates and reg.beside.rates
    assert all(0.0 <= rate <= 1.0 for rate in reg.decision.rates + reg.beside.rates)
    assert 1 <= reg.realisable_seeds <= len(reg.seeds) and 1 <= reg.in_band_draws <= len(reg.seeds)
    assert len(reg.sha256) == 64


@pytest.mark.parametrize(("edit", "message"), [
    (_set("law.ratio", 2.27), r"'ratio': \(2\.27, 1\.6\)"),
    (_set("law.halves_at", 0.65), r"law\.halves_at is 0\.65; the N=3 law never halves"),
    (_set("law.coprime", 5), r"'coprime': \(5, 7\)"),
    (_set("law.law", "even_split"), "this tool implements"),
    (_set("definitions.map", "nominal_inversion"), "this tool implements"),
    (_set("definitions.rate_scope", "every_bar"), "this tool implements"),
    (_set("definitions.tie", "larger_period"), "this tool implements"),
    (_set("decision.in_band_draws", 25), "are not counts of the 24 registered seeds"),
    (_set("decision.realisable_seeds", 0), "are not counts of the"),
    (_set("population.seeds.last", 0), "is empty"),
    (_set("referent.beside", "trading_rates_outer"), "name one reading"),
    (_set("referent.decision", "owner_change"), r"has no `owner_change.rows`"),
    (_set("referent.population", "fig99"), r"has no `fig99`"),
    (_set("referent.topic", "data/../tools"), r"is not a repo-relative POSIX folder"),
    (_set("referent.topic", "data/./mined/nvoice/texture_3v"), r"is not a repo-relative POSIX folder"),
    (_set("referent.topic", "data//mined/nvoice/texture_3v"), r"is not a repo-relative POSIX folder"),
    (_set("referent.topic", "data/mined/nvoice/texture_3v/"), r"is not a repo-relative POSIX folder"),
    (_set("referent.topic", "/data/mined/nvoice/texture_3v"), r"is not a repo-relative POSIX folder"),
    (_set("referent.topic", "tools"), r"is not a repo-relative POSIX folder"),
    (_set("referent.artefact", "../clock.yaml"), "is not a bare file name"),
    (_set("population.census_topic", "data\\mined"), r"is not a repo-relative POSIX folder"),
    (_set("stop", ""), "must be non-empty text"),
    (_set("surprise", 1), r"unknown keys \['surprise'\]"),
])
def check_a_malformed_registration_is_refused(tmp_path: Path, edit: Edit, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        clk.registration(topic=_topic(tmp_path, edit))


def _law_block(*, supported: object) -> dict[str, object]:
    return {"late_shortening": {"supported": supported}, "turn_ratio": {"pooled_mean_ratio": 1.6}}


@pytest.mark.parametrize("supported", [True, None, "no"])
def check_a_staged_late_shortening_that_is_supported_or_no_verdict_is_refused(supported: object) -> None:
    """The N=3 halving is None only while late shortening is NOT supported; where an N=3 period would halve if it
    were is a design question no registration value may answer (the N=2 press share is not it)."""
    law = _live()["law"]
    assert clk._law(raw=law, block=_law_block(supported=False), where="fixture") == N3
    with pytest.raises(AssertionError, match=r"late_shortening\.supported is .*a design question"):
        clk._law(raw=law, block=_law_block(supported=supported), where="fixture")


def check_a_staged_rate_that_is_not_its_own_share_is_refused() -> None:
    row = {"movement": "fixture", "changes": 1, "pairs": 4, "rate": 0.3}
    block = {"r": {"rows": [row], "q10_50_90": [0.0, 0.1, 0.5]}}
    with pytest.raises(AssertionError, match=r"states rate 0\.3 for 1/4"):
        clk.reading(block=block, name="r", where="fixture")
    with pytest.raises(AssertionError, match="outside"):
        clk.reading(block={"r": {"rows": [row | {"rate": 1.25}], "q10_50_90": [0.0, 0.1, 0.5]}}, name="r",
                    where="fixture")
    zero = clk.reading(block={"r": {"rows": [row | {"changes": 0, "rate": 0.0}], "q10_50_90": [0.0, 0.0, 0.0]}},
                       name="r", where="fixture")
    assert zero.rates == (0.0,) and zero.band == (0.0, 0.0), "a real 0.0 rate is read, never excluded"


# --- the summary and the registered decision ---------------------------------------------------------------------

def _cell(*, periods: list[int], case: str, matched: tuple[str, float], nominal: tuple[str, float]
          ) -> dict[str, object]:
    return {"realisable_periods": periods, "drawn": {"case": case},
            clk.MATCHED: {"in_band": matched[0], "realised": matched[1]},
            clk.NOMINAL: {"in_band": nominal[0], "realised": nominal[1]}}


def check_the_summary_counts_realisable_seeds_each_maps_draws_and_the_zero_draws_realising_none() -> None:
    yes, no = pre.IN_BAND, pre.OUT_OF_BAND
    rows = [{"seed": 1, "readings": {"r": _cell(periods=[7, 8], case=clk.NO_OUTER_OWNER_CHANGE, matched=(yes, 0.0),
                                                nominal=(no, 0.1))}},
            {"seed": 2, "readings": {"r": _cell(periods=[], case=clk.TRADING, matched=(no, 0.0),
                                                nominal=(no, 0.0))}},
            {"seed": 3, "readings": {"r": _cell(periods=[2], case=clk.TRADING, matched=(yes, 0.3),
                                                nominal=(yes, 0.3))}},
            {"seed": 4, "readings": {"r": _cell(periods=[6], case=clk.NO_OUTER_OWNER_CHANGE, matched=(yes, 0.059),
                                                nominal=(yes, 0.0))}}]
    got = clk.reading_summary(rows=rows, name="r")
    assert got == {"realisable_seeds": 3, "unrealisable": [2],
                   "cases": {clk.TRADING: 2, clk.NO_OUTER_OWNER_CHANGE: 2},
                   "zero_draws_realising_none": {clk.MATCHED: 1, clk.NOMINAL: 1},
                   "matched_in_band": 3, "matched_out_of_band": [2], "nominal_in_band": 2,
                   "nominal_out_of_band": [1, 2]}


def check_a_seed_realising_no_pair_is_counted_out_of_the_median() -> None:
    def seed(rate: float | None) -> dict[str, object]:
        return {"by_period": [{"P": p, tr.WHOLE_PIECE_CHAIN: {"rate": rate}, tr.TRADE_ONLY: {"rate": None}}
                              for p in PERIODS]}
    got = clk.by_period_medians(rows=[seed(0.2), seed(0.4), seed(None)])
    assert got[tr.WHOLE_PIECE_CHAIN][1] == {"median": 0.3, "seeds": 2}
    assert got[tr.TRADE_ONLY][8] == {"median": None, "seeds": 0}


def check_the_decision_stands_at_both_thresholds_and_fires_below_either(tmp_path: Path) -> None:
    reg = clk.registration(topic=_topic(tmp_path))

    def verdict(realisable: int, in_band: int) -> str:
        part = {"realisable_seeds": realisable, "matched_in_band": in_band, "nominal_in_band": 0}
        return clk.decision(reg=reg, summary={reg.decision.name: part, reg.beside.name: part})["verdict"]
    assert verdict(reg.realisable_seeds, reg.in_band_draws) == clk.MAP_B_STANDS, "at least: the threshold itself"
    assert verdict(reg.realisable_seeds - 1, len(reg.seeds)) == clk.CLOCK_STOP_FIRES
    assert verdict(len(reg.seeds), reg.in_band_draws - 1) == clk.CLOCK_STOP_FIRES


# --- the wiring on one real plan ---------------------------------------------------------------------------------

def check_one_real_seed_is_proved_rerolled_drawn_and_mapped(tmp_path: Path) -> None:
    """The registration's own genre and first seed: HEAD's blocks are proved at HEAD's clock, re-placed with no press
    bar under the N=3 clock, rolled at every P; the draw is production's ONE stream (the piece's seed on
    SEED_AXIS_OWNER_PERIOD_SALT), each reading's drawn rate is one of its rows, and the matched P is the one whose
    exact realised rate lies nearest the drawn rate's exact decimal."""
    reg = clk.registration(topic=_topic(tmp_path))
    read = plan_read(genre=reg.genre, seed=reg.seeds[0], home_key=None)
    assert read.stage_reached == DONE, read.refusal
    got = clk.measure(read=read, reg=reg)
    assert got.checked_bars and got.row is not None
    row = got.row
    assert row["u"] == axis_rng(seed=reg.seeds[0], salt=SEED_AXIS_OWNER_PERIOD_SALT).random()
    assert [cell["P"] for cell in row["by_period"]] == list(PERIODS)
    assert all(block["press"] is None for block in row["sub_blocks"]), "the N=3 clock never halves"
    realised = {cell["P"]: cell[reg.rate_scope] for cell in row["by_period"]}
    for part in (reg.decision, reg.beside):
        cell = row["readings"][part.name]
        assert cell["drawn"]["rate"] in part.rates
        want = min((p for p in PERIODS if realised[p]["pairs"]), key=lambda p: (abs(
            Fraction(realised[p]["changes"], realised[p]["pairs"]) - Fraction(str(cell["drawn"]["rate"]))), p))
        assert cell[clk.MATCHED]["P"] == want and cell[clk.MATCHED]["realised"] == realised[want]["rate"]
