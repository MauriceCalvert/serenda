# lawcheck: M008 analysis tool -- S2.1's N=3 clock CLI: reads its registration first, builds S0 (v)'s prelude plans once, re-rolls each seed's proved trade blocks under the N=3 law at every P, maps each seed's one drawn Bach rate to a P by realised-rate matching and by nominal inversion, and stages the per-seed table, the registered decision and the provenance
"""nvoice_s2_clock -- S2.1: the N=3 owner clock, MEASURED before any clock code (the S2 build plan's S2.1;
prelude_voices.md sec 4.4 N=3, sec 9 "Still open").

    .venv\\Scripts\\python.exe tools\\research\\nvoice_s2_clock.py
    .venv\\Scripts\\python.exe tools\\research\\nvoice_s2_clock.py --topic output\\s2_clock_trial

THE QUESTION. prelude3's clock will draw one per-piece Bach owner-change RATE and must turn it into a period P in
1..8 of the period_pair law. The rate a P REALISES over the engine's own blocks is not its nominal rate (sec 3.5),
so the default map (b) MATCHES realised rates, and the nominal inversion (a) is staged beside it as the comparator.
Map (b) compares a rate with a rate (L028): the realised rate is COUNTED -- changing pairs over pairs of the
registered scope -- never derived from a bar count, and no rate is divided. Map (a)'s nominal rate IS bar
arithmetic (two owner changes over a role cycle's P + b(P) bar pairs: one unit over the same unit, so L028 holds),
and that arithmetic is why it is only the comparator.

TWO PAIR DEFINITIONS, NOT ONE. The Bach rate counts adjacent pairs of lone-runner bars (`texture_3v/clock.yaml`,
each reading's `pair_definition`; the outer reading's pair is two bars each a lone TOP or a lone BASS runner). The
engine's realised rate is the registered R6 scope (`plan_census_trade_roles`): `whole_piece_chain` counts adjacent
SPUN bars, the chain reset at every bar that is not spun (a pedal, a cadence, a bar outside the body). Both are
owner changes per adjacent pair of figure-carrying bars, each read off its own side's evidence.

THE REGISTRATION (`<topic>/preregistration.yaml`) is read FIRST, whole, before any plan is built (`registration`).
Every value it states that the data or the law also states is ASSERTED equal: the ratio is the staged population's
turn ratio and the key the law's constant (`CARRIER_SWAP_COPRIME_BARS`). The halving is None, which holds only
while the staged late-shortening test is NOT supported: a supported verdict asks where an N=3 period would halve,
which no design states (the N=2 recipe's press share is not that answer), so it stops the run as a design question.
Both readings are trading readings of the staged population, every rate on [0, 1] and equal to its own changes /
pairs; every definition token is one this tool implements. A registration the data or the code does not honour
stops the run before a plan is built.

PER SEED of the population (the S0 census's plans of the registered genre and seeds, each at its seed-drawn key)
the plan is built once (`nvoice_plan_read.plan_read`). Its blocks and migration run are HEAD's, PROVED against the
plan at HEAD's N=2 clock (`nvoice_plan_blocks.device_blocks`, `plan_census_trade.trade_inputs`). Its swap blocks are
then re-placed under the N=3 clock (`plan_census_trade_roles.swap_blocks`: no press bar, since it never halves) and
re-rolled at every P by census (v)'s own `sweep` (`period_rates`), every other bar keeping the plan's own lead
role, and each P's realised rate is counted under both R6 scopes. The sweep REFUSES a seed whose contract never
trades: its rate would not move with P, so every draw would 'match' it at P=1. A plan the engine refuses realises
nothing and is listed.

THE DRAW is the ONE per-piece draw production will make: `inverse_cdf` over the reading's rows -- one per piece,
unweighted, ascending -- on `axis_rng(seed, SEED_AXIS_OWNER_PERIOD_SALT)` (739). The same u draws from both
readings. The drawn rate is the staged DECIMAL, the value S2.5's preset rows will hold, and the maps take it
EXACTLY (`exact_rate`: its shortest repr as a Fraction), so an exact tie between two realised rates is a tie, never
settled by the float's binary rounding.

THE MAPS. (b) `matched_period`: the P whose REALISED rate (the registered scope, exact changes / pairs) lies nearest
the drawn rate. (a) `nominal_period`: the P whose NOMINAL rate (`nominal_rates`) lies nearest it. Ties go to the
smaller P; a P realising no pair has no rate and is never matched. A band judges the STAGED (rounded) rate, so the
verdict can be re-read off the table.

ZERO RATES (a session decision under delegation, 2026-09-25). A rate is admitted on [0, 1] (`checked_rate`), NOT
(0, 1]: `trading_rates_outer` holds five real 0.0 rates, pieces whose outer voices never trade the figure, and a
zero is a faithful Bach measurement, never refused or excluded. Drawn, it is the NAMED case NO_OUTER_OWNER_CHANGE
(`rate_case`), and both maps take it by the same nearest-rate rule: to the P whose rate lies nearest 0, never by a
division and never as a sentinel P. That P realises the FEWEST owner changes, which need not be none: the case names
the drawn Bach rate, not the realised schedule, so each reading's summary stages how many zero draws land on a P
that realises none (`zero_draws_realising_none`).

THE DECISION (registered): (b) stands when at least `decision.realisable_seeds` seeds realise a rate inside the
decision reading's q10-q90 at some P AND at least `decision.in_band_draws` seeds' matched P realises a rate in that
band; otherwise the clock stop fires (risk 11), and the registration's `stop` says what is held. The beside reading
and map (a) are staged with the same counts, and decide nothing.

The topic receives `clock_n3.yaml` ({law, readings, nominal_by_period, summary, rows}; the summary's realised
medians by P carry the count of seeds each is over), `predictions.yaml` and `provenance.json`: the old provenance
removed first, every table next, the provenance LAST. The draw path is ASSERTED clean
(`nvoice_code_state.plan_draw_state`) before the first plan and again, over the whole import closure, before
anything is written. The census topic is left out of the data scan: the plan chain never reads it, its population
file is pinned by sha256, and its own re-stage rides the same change.
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import Mapping, Sequence

import yaml

import nvoice_plan_blocks as blk
import nvoice_preregistration as pre
import plan_census_trade as pct
import plan_census_trade_roles as tr
import texture_grammar_stats as st
from axis_draw.axis_streams import axis_rng
from close.close_length import inverse_cdf
from common.constants import SEED_AXIS_OWNER_PERIOD_SALT
from common.constants_texture import TENURE_LAW_PERIOD_PAIR
from common.constants_two_voice_texture import CARRIER_SWAP_COPRIME_BARS
from composition_model.device_schedule_geometry import recipes
from nvoice_code_state import REPO, plan_draw_state, plan_provenance, write_plan_provenance
from nvoice_plan_population_load import POPULATION_FILE, PlanKey
from nvoice_plan_read import DONE, PlanRead, plan_read
from nvoice_reporter_shell import file_sha256, population
from nvoice_settings import PROVENANCE_FILE
from planner.device_schedule_owner import bass_led_bars

TOOL = "tools/research/nvoice_s2_clock.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "s2_clock"
SCHEMA, VERSION = "nvoice_s2_clock_preregistration", 1
TOP_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "source", "population", "law", "referent", "definitions", "decision",
            "stop")
POPULATION_KEYS = ("census_topic", "genre", "seeds", "proxy")
SEED_RANGE_KEYS = ("first", "last")
LAW_KEYS = ("law", "ratio", "coprime", "halves_at", "as_written")
REFERENT_KEYS = ("topic", "artefact", "population", "decision", "beside")
DEFINITION_KEYS = ("map", "comparator", "rate_scope", "tie")
DECISION_KEYS = ("realisable_seeds", "in_band_draws", "as_written")
READING_ROW_KEYS = ("movement", "changes", "pairs", "rate")
DATA_ROOT = "data"                                  # a registered folder lives under data/, as a census topic does
# the tokens this tool implements, one each (module docstring, THE MAPS)
REALISED_RATE_MATCHING, NOMINAL_INVERSION = "realised_rate_matching", "nominal_inversion"
SMALLER_PERIOD = "smaller_period"
NO_OUTER_OWNER_CHANGE, TRADING = "no_outer_owner_change", "trading"   # a drawn rate's case (ZERO RATES)
CASES = (TRADING, NO_OUTER_OWNER_CHANGE)
CLOCK_ARTEFACT, PREDICTIONS = "clock_n3.yaml", "predictions.yaml"
MAP_B_STANDS, CLOCK_STOP_FIRES = "map (b) stands", "clock stop fires"
MATCHED, NOMINAL = "matched", "nominal"             # a draw's two maps, (b) and (a)


@dataclass(frozen=True)
class Reading:
    """One staged trading reading of the Bach clock population: its per-piece rates and its q10-q90 band."""
    name: str
    rates: tuple[float, ...]
    band: tuple[float, float]


@dataclass(frozen=True)
class Registration:
    sha256: str
    census_topic: Path
    genre: str
    seeds: tuple[int, ...]
    clock: blk.CensusClock        # the N=3 law's, asserted against the staged data and the law's key
    referent: Path                # the staged clock artefact both readings were read from
    decision: Reading
    beside: Reading
    rate_scope: str               # one of plan_census_trade_roles.RATE_SCOPES: what map (b) matches and bands judge
    realisable_seeds: int
    in_band_draws: int
    as_written: str
    stop: str


@dataclass(frozen=True)
class Measured:
    """One plan: its key, how far it built, and (built) its table row and self-check (c)'s proved body bars."""
    key: PlanKey
    stage_reached: str
    refusal: Mapping[str, object] | None
    row: Mapping[str, object] | None
    checked_bars: int | None


# --- rates, draws and the two maps ------------------------------------------------------------------------------

def checked_rate(*, rate: object, where: str) -> float:
    """A per-piece owner-change rate, admitted on [0, 1]: 0 is a piece that never changes owner (ZERO RATES)."""
    assert isinstance(rate, (int, float)) and not isinstance(rate, bool) and 0.0 <= rate <= 1.0, (
        f"{where}: rate {rate!r} is outside [0, 1]. An owner-change rate is changing pairs per pair; 0 -- a piece "
        f"whose outer voices never trade the figure -- is admitted, never refused or excluded")
    return float(rate)


def rate_case(*, rate: float) -> str:
    """NO_OUTER_OWNER_CHANGE for a 0.0 rate (a piece whose outer voices never trade the figure), else TRADING."""
    return NO_OUTER_OWNER_CHANGE if checked_rate(rate=rate, where="rate_case") == 0.0 else TRADING


def exact_rate(*, rate: float, where: str) -> Fraction:
    """A staged rate as the exact DECIMAL it states (its shortest repr, which a three-place staged share is), never
    the float's binary value: the maps compare it with exact realised rates, and a tie must be a tie (THE DRAW)."""
    return Fraction(str(checked_rate(rate=rate, where=where)))


def draw(*, rates: Sequence[float], u: float) -> float:
    """The ONE per-piece draw: `inverse_cdf` of *u* over *rates* ascending, each row one piece, unweighted."""
    ordered = sorted(checked_rate(rate=rate, where="draw") for rate in rates)
    assert ordered, "draw: a clock population with no row has nothing to draw"
    cdf = tuple((i, (i + 1) / len(ordered)) for i in range(len(ordered)))
    return ordered[inverse_cdf(cdf=cdf, u=u)]


def nearest_period(*, rate: float, by_period: Mapping[int, Fraction | None], what: str) -> int:
    """The P whose rate in *by_period* lies nearest *rate* (taken exactly, `exact_rate`), the smaller P on a tie.
    The table covers exactly P in 1..8; a P with no rate (None: it realises no pair) is never picked."""
    target = exact_rate(rate=rate, where=what)
    assert set(by_period) == set(tr.PERIODS), (
        f"{what}: a period table over {sorted(by_period)}; the clock's P is exactly "
        f"{tr.PERIODS.start}..{tr.PERIODS.stop - 1} (outside: {sorted(set(by_period) - set(tr.PERIODS))})")
    rated = {p: value for p, value in by_period.items() if value is not None}
    assert rated, f"{what}: no period realises a pair, so a rate has nothing to match"
    return min(rated, key=lambda p: (abs(rated[p] - target), p))


def matched_period(*, rate: float, realised: Mapping[int, Fraction | None]) -> int:
    """Map (b), the default: the P whose REALISED rate over the seed's own blocks lies nearest the drawn rate."""
    return nearest_period(rate=rate, by_period=realised, what="matched_period (map b)")


def nominal_rates(*, clock: blk.CensusClock) -> dict[int, Fraction]:
    """P -> its NOMINAL owner-change rate at *clock* (sec 3.5): one role cycle, a soprano turn of P and its bass turn
    of b(P), changes owner at two of its P + b(P) cyclic bar pairs -- block ends and migration ignored, which is
    what 'nominal' means."""
    cycle_changes = 2            # a role cycle hands the figure over twice: soprano -> bass, and back
    return {p: Fraction(cycle_changes, p + bass_led_bars(period=p, ratio=clock.ratio, coprime=clock.coprime))
            for p in tr.PERIODS}


def nominal_period(*, rate: float, clock: blk.CensusClock) -> int:
    """Map (a), the comparator: the P whose NOMINAL rate lies nearest the drawn rate."""
    return nearest_period(rate=rate, by_period=nominal_rates(clock=clock), what="nominal_period (map a)")


# --- the registration, read first and whole --------------------------------------------------------------------

def _folder(*, text: str, where: str) -> Path:
    """A registered folder: repo-relative POSIX under data/, every `/`-separated component a name (no empty, `.` or
    `..` component, no backslash), and existing. The RAW text is split: a path parser would drop a `.` or an empty
    component before the guard could see it."""
    parts = text.split("/")
    assert "\\" not in text and parts[0] == DATA_ROOT and not {"", ".", ".."} & set(parts), (
        f"{where}: {text!r} is not a repo-relative POSIX folder under {DATA_ROOT}/ (no empty, `.` or `..` "
        f"component, no backslash)")
    folder = REPO.joinpath(*parts)
    assert folder.is_dir(), f"{where}: {folder} is not a folder"
    return folder


def _file_name(*, text: str, where: str) -> str:
    assert text not in (".", "..") and not {"/", "\\"} & set(text), (
        f"{where}: {text!r} is not a bare file name (no `/`, `\\`, `.` or `..`)")
    return text


def _staged(*, block: Mapping[str, object], keys: Sequence[str], where: str) -> object:
    """The staged value at the nested *keys*; a missing level is refused, naming the path to re-stage."""
    got: object = block
    for depth, key in enumerate(keys):
        assert isinstance(got, dict) and key in got, (
            f"{where}: the staged population has no `{'.'.join(keys[:depth + 1])}` -- re-stage it "
            f"(tools/research/mine_texture_grammar.py) or fix the registration")
        got = got[key]
    return got


def reading(*, block: Mapping[str, object], name: str, where: str) -> Reading:
    """A staged trading reading (`texture_grammar_clock.trading_reading`): its rows' per-piece rates, each on [0, 1]
    and equal to its own changes / pairs at the staged places, and its q10-q90."""
    rows = _staged(block=block, keys=(name, "rows"), where=where)
    assert isinstance(rows, list) and rows, f"{where}: reading `{name}` has no rows"
    rates = []
    for i, raw in enumerate(rows):
        row = pre.exact(raw=raw, keys=READING_ROW_KEYS, where=f"{where}: {name}.rows[{i}]")
        changes, pairs = (pre.integer(row=row, key=key, where=f"{where}: {name}.rows[{i}]")
                          for key in ("changes", "pairs"))
        rate = checked_rate(rate=row["rate"], where=f"{where}: {name}.rows[{i}]")
        assert pairs > 0 and rate == st.share(part=changes, whole=pairs), (
            f"{where}: {name}.rows[{i}] states rate {rate} for {changes}/{pairs}; a staged rate is its own share")
        rates.append(rate)
    quantiles = _staged(block=block, keys=(name, "q10_50_90"), where=where)
    assert isinstance(quantiles, list) and len(quantiles) == 3, f"{where}: `{name}.q10_50_90` is not three quantiles"
    low, _mid, high = (checked_rate(rate=q, where=f"{where}: {name}.q10_50_90") for q in quantiles)
    assert low <= high, f"{where}: `{name}` q10 {low} lies above q90 {high}"
    return Reading(name=name, rates=tuple(rates), band=(low, high))


def _law(*, raw: object, block: Mapping[str, object], where: str) -> blk.CensusClock:
    """The registered N=3 law, each value ASSERTED against its other home: the staged turn ratio, the law's key, and
    a halving of None -- which holds only while the staged late-shortening test is NOT supported (module docstring,
    THE REGISTRATION)."""
    law = pre.exact(raw=raw, keys=LAW_KEYS, where=f"{where}: law")
    pre.one_of(row=law, key="law", allowed=(TENURE_LAW_PERIOD_PAIR,), where=f"{where}: law")
    pre.text(row=law, key="as_written", where=f"{where}: law")
    supported = _staged(block=block, keys=("late_shortening", "supported"), where=where)
    assert supported is False, (
        f"{where}: the staged late_shortening.supported is {supported!r}. The N=3 law's halving is None only while "
        f"late shortening is NOT supported; a supported verdict asks where an N=3 period halves, which no design "
        f"states (the N=2 recipe's press share is not that answer) -- a design question, never a registration edit")
    assert law["halves_at"] is None, (
        f"{where}: law.halves_at is {law['halves_at']!r}; the N=3 law never halves (the staged late shortening is "
        f"not supported) -- register null")
    clock = blk.CensusClock(ratio=pre.number(body=law, key="ratio", where=f"{where}: law"),
                            coprime=pre.integer(row=law, key="coprime", where=f"{where}: law"), halves_at=None)
    ratio = _staged(block=block, keys=("turn_ratio", "pooled_mean_ratio"), where=where)
    stated = {"ratio": (clock.ratio, ratio), "coprime": (clock.coprime, CARRIER_SWAP_COPRIME_BARS)}
    wrong = {key: pair for key, pair in stated.items() if pair[0] != pair[1]}
    assert not wrong, (f"{where}: law value -> (registered, its other home: the staged turn ratio, "
                       f"CARRIER_SWAP_COPRIME_BARS): {wrong}. The registration is stale; re-register, never "
                       f"re-stage to fit")
    return clock


def registration(*, topic: Path) -> Registration:
    """The topic's pre-registration, every block key-checked, every value its data or the law also states asserted
    equal to them, and every definition token one this tool implements."""
    body = pre.read(directory=topic, schema=SCHEMA, version=VERSION, keys=TOP_KEYS)
    where = str(topic / pre.REGISTRATION_FILE)
    pre.text(row=body, key="source", where=where)
    people = pre.exact(raw=body["population"], keys=POPULATION_KEYS, where=f"{where}: population")
    span = pre.exact(raw=people["seeds"], keys=SEED_RANGE_KEYS, where=f"{where}: population.seeds")
    first, last = (pre.integer(row=span, key=key, where=f"{where}: population.seeds") for key in SEED_RANGE_KEYS)
    assert first <= last, f"{where}: population.seeds {first}..{last} is empty"
    pre.text(row=people, key="proxy", where=f"{where}: population")
    ref = pre.exact(raw=body["referent"], keys=REFERENT_KEYS, where=f"{where}: referent")
    referent = (_folder(text=pre.text(row=ref, key="topic", where=f"{where}: referent"),
                        where=f"{where}: referent.topic")
                / _file_name(text=pre.text(row=ref, key="artefact", where=f"{where}: referent"),
                             where=f"{where}: referent"))
    assert referent.is_file(), f"{where}: the referent {referent} is not a staged artefact"
    artefact = yaml.safe_load(referent.read_text(encoding="utf-8"))
    block = _staged(block=artefact, keys=(pre.text(row=ref, key="population", where=f"{where}: referent"),),
                    where=str(referent))
    names = [pre.text(row=ref, key=key, where=f"{where}: referent") for key in ("decision", "beside")]
    assert names[0] != names[1], f"{where}: referent.decision and referent.beside name one reading, {names[0]!r}"
    defs = pre.exact(raw=body["definitions"], keys=DEFINITION_KEYS, where=f"{where}: definitions")
    for key, allowed in (("map", (REALISED_RATE_MATCHING,)), ("comparator", (NOMINAL_INVERSION,)),
                         ("tie", (SMALLER_PERIOD,))):
        pre.one_of(row=defs, key=key, allowed=allowed, where=f"{where}: definitions")
    rule = pre.exact(raw=body["decision"], keys=DECISION_KEYS, where=f"{where}: decision")
    thresholds = [pre.integer(row=rule, key=key, where=f"{where}: decision")
                  for key in ("realisable_seeds", "in_band_draws")]
    assert all(1 <= n <= last - first + 1 for n in thresholds), (
        f"{where}: decision thresholds {thresholds} are not counts of the {last - first + 1} registered seeds")
    return Registration(
        sha256=file_sha256(path=topic / pre.REGISTRATION_FILE),
        census_topic=_folder(text=pre.text(row=people, key="census_topic", where=f"{where}: population"),
                             where=f"{where}: population.census_topic"),
        genre=pre.text(row=people, key="genre", where=f"{where}: population"), seeds=tuple(range(first, last + 1)),
        clock=_law(raw=body["law"], block=block, where=where), referent=referent,
        decision=reading(block=block, name=names[0], where=str(referent)),
        beside=reading(block=block, name=names[1], where=str(referent)),
        rate_scope=pre.one_of(row=defs, key="rate_scope", allowed=tr.RATE_SCOPES, where=f"{where}: definitions"),
        realisable_seeds=thresholds[0], in_band_draws=thresholds[1],
        as_written=pre.text(row=rule, key="as_written", where=f"{where}: decision"),
        stop=pre.text(row=body, key="stop", where=where))


# --- one seed ---------------------------------------------------------------------------------------------------

def _exact(*, scope: Mapping[str, object]) -> Fraction | None:
    """A `scope_rates` entry's exact rate, changes / pairs; None with no pair (never 0)."""
    return Fraction(scope["changes"], scope["pairs"]) if scope["pairs"] else None


def period_rates(*, t: pct.Trade, clock: blk.CensusClock
                 ) -> tuple[list[tr.SwapBlock], dict[int, dict[str, object]]]:
    """*t*'s swap blocks re-placed under *clock*, and P -> their rates under both R6 scopes re-rolled at P: census
    (v)'s own `sweep`, read at its press halving (a clock that never halves places no press bar, so both of its
    halvings are this roll). The sweep REFUSES blocks that never trade (module docstring, PER SEED)."""
    swap = tr.swap_blocks(blocks=t.blocks, contract=t.contract, total_bars=t.total_bars, clock=clock)
    rows = tr.sweep(blocks=swap, plan_roles=t.roles, spun=t.spun, migration=t.migration, clock=clock)
    return swap, {row["P"]: {scope: row[scope] for scope in tr.RATE_SCOPES} for row in rows
                  if row["halving"] == tr.PRESS}


def reading_row(*, part: Reading, u: float, rounded: Mapping[int, float | None],
                realised: Mapping[int, Fraction | None], clock: blk.CensusClock) -> dict[str, object]:
    """One seed under one reading: the periods whose staged rate lies in its band, the drawn rate and its case, and
    each map's P with the staged rate that P realises and its band verdict."""
    low, high = part.band
    rate = draw(rates=part.rates, u=u)
    picked = {MATCHED: matched_period(rate=rate, realised=realised), NOMINAL: nominal_period(rate=rate, clock=clock)}
    return {"band": [low, high],
            "realisable_periods": [p for p in tr.PERIODS
                                   if pre.band_verdict(value=rounded[p], low=low, high=high) == pre.IN_BAND],
            "drawn": {"rate": rate, "case": rate_case(rate=rate)},
            **{name: {"P": p, "realised": rounded[p],
                      "in_band": pre.band_verdict(value=rounded[p], low=low, high=high)}
               for name, p in picked.items()}}


def seed_row(*, read: PlanRead, reg: Registration) -> tuple[dict[str, object], int]:
    """One built plan's row, and the body bars self-check (c) proved: HEAD's blocks proved at HEAD's clock, the swap
    blocks re-rolled under the N=3 clock at every P, and both readings drawn and mapped."""
    head = blk.head_clock(devices=recipes().devices)
    found = blk.device_blocks(read=read, clock=head)
    t = pct.trade_inputs(blocks=found.blocks, figurations=read.plan.figurations, contract=read.brief.contract,
                         total_bars=read.plan.total_bars, migration=found.break_plan.migration, clock=head)
    swap, by_period = period_rates(t=t, clock=reg.clock)
    rounded = {p: by_period[p][reg.rate_scope]["rate"] for p in tr.PERIODS}
    realised = {p: _exact(scope=by_period[p][reg.rate_scope]) for p in tr.PERIODS}
    u = axis_rng(seed=read.brief.seed, salt=SEED_AXIS_OWNER_PERIOD_SALT).random()
    first, run = t.migration if t.migration is not None else (None, None)
    row = {"genre": read.genre, "seed": read.seed, "key": read.brief.home_key, "total_bars": t.total_bars,
           "sub_blocks": [{"start": b.start, "bars": b.bars, "device": b.device, "press": b.press} for b in swap],
           "migration": {"bar": first, "run": run}, "u": u,
           "by_period": [{"P": p, **by_period[p]} for p in tr.PERIODS],
           "readings": {part.name: reading_row(part=part, u=u, rounded=rounded, realised=realised, clock=reg.clock)
                        for part in (reg.decision, reg.beside)}}
    return row, found.checked_bars


def measure(*, read: PlanRead, reg: Registration) -> Measured:
    if read.stage_reached != DONE:
        assert read.refusal is not None, f"{read.genre} {read.seed}: stopped at {read.stage_reached} with no refusal"
        return Measured(key=(read.genre, read.seed, read.home_key), stage_reached=read.stage_reached,
                        refusal=dataclasses.asdict(read.refusal), row=None, checked_bars=None)
    row, checked = seed_row(read=read, reg=reg)
    return Measured(key=(read.genre, read.seed, read.home_key), stage_reached=DONE, refusal=None, row=row,
                    checked_bars=checked)


# --- the staged tables -------------------------------------------------------------------------------------------

def refused(*, got: Sequence[Measured]) -> list[dict[str, object]]:
    return [{"genre": m.key[0], "seed": m.key[1], "home_key": m.key[2], **m.refusal} for m in got if m.refusal]


def reading_summary(*, rows: Sequence[Mapping[str, object]], name: str) -> dict[str, object]:
    """One reading over the built plans: the seeds that can realise a rate in its band at some P, each map's draws in
    band (and the seeds out of it), the drawn rates' cases, and how many zero draws each map lands on a P realising
    no owner change (ZERO RATES: the P nearest 0 need not realise none)."""
    cells = [(row["seed"], row["readings"][name]) for row in rows]
    zero = [cell for _s, cell in cells if cell["drawn"]["case"] == NO_OUTER_OWNER_CHANGE]
    out = {"realisable_seeds": sum(bool(cell["realisable_periods"]) for _s, cell in cells),
           "unrealisable": [seed for seed, cell in cells if not cell["realisable_periods"]],
           "cases": {case: sum(cell["drawn"]["case"] == case for _s, cell in cells) for case in CASES},
           "zero_draws_realising_none": {key: sum(cell[key]["realised"] == 0.0 for cell in zero)
                                         for key in (MATCHED, NOMINAL)}}
    for key in (MATCHED, NOMINAL):
        out[f"{key}_in_band"] = sum(cell[key]["in_band"] == pre.IN_BAND for _s, cell in cells)
        out[f"{key}_out_of_band"] = [seed for seed, cell in cells if cell[key]["in_band"] != pre.IN_BAND]
    return out


def by_period_medians(*, rows: Sequence[Mapping[str, object]]) -> dict[str, dict[int, dict[str, object]]]:
    """Per R6 scope, P -> the median realised rate over the built seeds that realise a pair at that P, and how many
    seeds that is: a seed realising no pair has no rate, so it is COUNTED out of the median, never silently."""
    out: dict[str, dict[int, dict[str, object]]] = {}
    for scope in tr.RATE_SCOPES:
        rates = {p: [cell[scope]["rate"] for row in rows for cell in row["by_period"]
                     if cell["P"] == p and cell[scope]["rate"] is not None] for p in tr.PERIODS}
        out[scope] = {p: {"median": round(median(got), st.SHARE_PLACES) if got else None, "seeds": len(got)}
                      for p, got in rates.items()}
    return out


def decision(*, reg: Registration, summary: Mapping[str, object]) -> dict[str, object]:
    """The registered decision over the DECISION reading: both counts at or above their thresholds, or the stop."""
    got = summary[reg.decision.name]
    rows = [{"name": name, "reading": reg.decision.name, "band": list(reg.decision.band), "value": got[key],
             "at_least": need, "verdict": pre.band_verdict(value=got[key], low=need, high=None)}
            for name, key, need in (("realisable_seeds", "realisable_seeds", reg.realisable_seeds),
                                    ("in_band_draws", f"{MATCHED}_in_band", reg.in_band_draws))]
    stands = all(row["verdict"] == pre.IN_BAND for row in rows)
    return {"decision_rule": reg.as_written, "rows": rows, "verdict": MAP_B_STANDS if stands else CLOCK_STOP_FIRES,
            "stop": reg.stop,
            "beside": {reg.beside.name: {key: summary[reg.beside.name][key]
                                         for key in ("realisable_seeds", f"{MATCHED}_in_band")}},
            "comparator": {NOMINAL_INVERSION: {name: summary[name][f"{NOMINAL}_in_band"]
                                               for name in (reg.decision.name, reg.beside.name)}}}


def staged(*, reg: Registration, got: Sequence[Measured]) -> dict[str, dict[str, object]]:
    """Every artefact but the provenance, computed WHOLE before a byte is written."""
    rows = [m.row for m in got if m.row is not None]
    summary = {part.name: reading_summary(rows=rows, name=part.name) for part in (reg.decision, reg.beside)}
    table = {"law": {**dataclasses.asdict(reg.clock), "rate_scope": reg.rate_scope},
             "readings": {r.name: {"band": list(r.band), "rows": len(r.rates),
                                   "zero_rates": sum(rate_case(rate=x) == NO_OUTER_OWNER_CHANGE for x in r.rates)}
                          for r in (reg.decision, reg.beside)},
             "nominal_by_period": {p: round(float(v), st.SHARE_PLACES)
                                   for p, v in nominal_rates(clock=reg.clock).items()},
             "summary": {"seeds": len(got), "built": len(rows), "refused": refused(got=got), "by_reading": summary,
                         "realised_median_by_period": by_period_medians(rows=rows)},
             "rows": rows}
    return {CLOCK_ARTEFACT: table, PREDICTIONS: decision(reg=reg, summary=summary)}


def provenance(*, topic: Path, reg: Registration, got: Sequence[Measured]) -> dict[str, object]:
    """The run's record, its draw path ASSERTED clean over the whole import closure (the census topic left out of
    the data scan: module docstring); nothing written."""
    checked = [m.checked_bars for m in got if m.checked_bars is not None]
    return plan_provenance(
        out_dir=topic, tool=TOOL, registration_sha256=reg.sha256,
        population_sha256=file_sha256(path=reg.census_topic / POPULATION_FILE),
        plans=[{"genre": m.key[0], "seed": m.key[1], "home_key": m.key[2], "stage_reached": m.stage_reached}
               for m in got],
        refused=refused(got=got),
        cross_checks={"owner_bars_checked": sum(checked), "device_plans_proved": len(checked)},
        exclude=(reg.census_topic,),
        extra={"census_topic": reg.census_topic.relative_to(REPO).as_posix(),
               "referent": {"path": reg.referent.relative_to(REPO).as_posix(),
                            "sha256": file_sha256(path=reg.referent)},
               "artefacts": [CLOCK_ARTEFACT, PREDICTIONS, PROVENANCE_FILE]})


def stage(*, topic: Path, artefacts: Mapping[str, Mapping[str, object]], record: Mapping[str, object]) -> None:
    """The previous provenance FIRST (a part-written topic never pins a HEAD to tables it did not write), every
    table next, the provenance LAST."""
    assert sorted(artefacts) == sorted([CLOCK_ARTEFACT, PREDICTIONS]), f"stage: the run staged {list(artefacts)}"
    topic.mkdir(parents=True, exist_ok=True)
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    for name, data in artefacts.items():
        (topic / name).write_text(yaml.safe_dump(dict(data), sort_keys=False, width=120, allow_unicode=False),
                                  encoding="utf-8")
    write_plan_provenance(out_dir=topic, record=record)


def report(*, artefacts: Mapping[str, Mapping[str, object]]) -> None:
    predicted = artefacts[PREDICTIONS]
    for row in predicted["rows"]:
        print(f"{row['verdict']:>4}  {row['name']} ({row['reading']} {row['band']}): {row['value']} "
              f"(at least {row['at_least']})")
    print(f"beside {predicted['beside']}  comparator {predicted['comparator']}")
    print(f"refused {artefacts[CLOCK_ARTEFACT]['summary']['refused']}")
    if predicted["verdict"] == MAP_B_STANDS:
        print(f"VERDICT: {MAP_B_STANDS}")
        return
    print("!" * 100 + f"\n!!! VERDICT: {CLOCK_STOP_FIRES} (risk 11) -- {predicted['stop']}\n" + "!" * 100)


def main(*, argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S2.1's N=3 clock measurement (the S2 build plan, S2.1).")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC,
                    help="the folder holding preregistration.yaml, which receives the artefacts "
                         "(default data/mined/nvoice/s2_clock)")
    topic = ap.parse_args(argv).topic.resolve()
    reg = registration(topic=topic)   # FIRST: a registration the data or the code does not honour stops early
    keys = population(census_topic=reg.census_topic, filters=[(reg.genre, reg.seeds)])
    assert len(keys) == len(reg.seeds) and all(key[2] is None for key in keys), (
        f"{topic}: the census population builds {list(keys)}; the registration speaks for {reg.genre} "
        f"{list(reg.seeds)}, each once at its seed-drawn key")
    plan_draw_state(out_dir=topic, exclude=(reg.census_topic,))   # a dirty draw path refuses before a single plan
    started, got = time.perf_counter(), []
    for genre, seed, home_key in keys:
        got.append(measure(read=plan_read(genre=genre, seed=seed, home_key=home_key), reg=reg))
        print(f"[{len(got)}/{len(keys)}] {genre} {seed}: {got[-1].stage_reached}", flush=True)
    artefacts = staged(reg=reg, got=got)
    stage(topic=topic, artefacts=artefacts, record=provenance(topic=topic, reg=reg, got=got))
    report(artefacts=artefacts)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
