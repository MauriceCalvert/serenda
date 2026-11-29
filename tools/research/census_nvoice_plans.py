# lawcheck: M008 analysis tool -- the S0 N=2 plan census's CLI: reads the registration and the plan population, builds every plan once, runs each census item over it, stages the item tables, the S1 seed set, the predicted-band comparison, the negative results and the provenance
"""census_nvoice_plans -- S0's N=2 census, items (i)-(viii), over PLAN data (prelude_voices.md sec 10 S0).

    .venv\\Scripts\\python.exe tools\\research\\census_nvoice_plans.py
    .venv\\Scripts\\python.exe tools\\research\\census_nvoice_plans.py --topic output\\plan_census_trial

"HEAD production functions over plan data; no render." The topic folder (default
`data/mined/nvoice/plan_census_2v/`) holds the two AUTHORED inputs and receives every artefact:

  1. `preregistration.yaml` is read FIRST, whole, before any plan is built (`registration`): exact keys, the
     bands, the quoted no-prior items and design values, the (v) stop's referent numbers, and every definition
     token checked against the module that implements it (`one_of`; a listed definition must name exactly the
     tokens the census stages). A registration the code does not implement stops the run here, never mid-way.
  2. `plan_population.yaml` (`nvoice_plan_population_load`), which must build the registration's referent seeds
     and the seed set's base at their seed-drawn keys.
  3. Every plan is built ONCE (`nvoice_plan_read.plan_read`, compose's plan prefix; an engine refusal is recorded,
     not raised) and handed to every census Item. The first plan of each genre goes first and its build and
     measurement times are printed, so the run's length is known before it is spent.
  4. Each Item's artefact is written as `{summary, rows}`; item (viii)'s `s1_seed_set.yaml` is the selection
     itself, joined from (iii)'s and (v)'s rows; `predictions.yaml` holds one row per registered band (value,
     band, verdict by `nvoice_preregistration.band_verdict`) and the (v) stop row; `negative_results.yaml` every
     item's recorded self-check failures and every refused plan; `provenance.json` the registration's and the
     population's sha256 (each as git stores the file, CRLF read as LF: `nvoice_reporter_shell.file_sha256`),
     the plans, the refusals and the cross-checks (the body bars `device_blocks`'s self-check (c) proved, every
     bar and every owner cause, and those bars per cause), and the code state.
  5. The draw path is ASSERTED clean twice (`nvoice_code_state.plan_draw_state`): before the first plan, and after
     the last, over the whole import closure, BEFORE anything is written. Every artefact is computed whole first
     (`staged`), and only then written (`stage`): the old provenance removed, every table, the provenance LAST. A
     run that refuses anywhere leaves the topic exactly as the previous run left it.

A number outside its band is a HARD STOP for interpretation, reported and never tuned; the tool exits 0 all the
same, because it is a measurement, not a gate.
"""
from __future__ import annotations

import argparse
import dataclasses
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import nvoice_preregistration as pre
import plan_census_arch as arch
import plan_census_candidates as candidates
import plan_census_ladder as ladder
import plan_census_seats as seats
import plan_census_seedset as seedset
import plan_census_solo as solo
import plan_census_trade as trade
import plan_census_trade_roles as roles
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_model import DeviceScheduleModel
from nvoice_code_state import REPO, plan_draw_state, plan_provenance, write_plan_provenance
from nvoice_plan_blocks import device_blocks, head_clock
from nvoice_plan_population_load import POPULATION_FILE, PlanKey, load_plan_population
from nvoice_plan_read import DONE, Item, PlanRead, plan_read
from nvoice_reporter_shell import file_sha256
from nvoice_settings import PROVENANCE_FILE

TOOL = "tools/research/census_nvoice_plans.py"
DEFAULT_TOPIC = REPO / "data" / "mined" / "nvoice" / "plan_census_2v"
SCHEMA, VERSION, VOICES = "nvoice_plan_census_preregistration", 1, 2
TOP_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "voices", "source_bands", "referent", "bands", "no_prior",
            "design_values", trade.REFERENT, "definitions", "seed_set", "hard_stop_rule")
REFERENT_KEYS = ("genre", "seeds", "p4_approved")
BAND_KEYS = ("low", "high", "as_written")
REOCTAVE, RELAXATIONS, ARCH_MOVES = "reoctave_share", "relaxations_on_referent", "arch_octave_moves_per_seed"
BANDS = (REOCTAVE, RELAXATIONS, ARCH_MOVES)
NO_PRIOR_KEYS = ("ladder", "solo", "halving", "trade_clock", "candidates")
BACH_CHANGE = "bach_per_piece_change"   # the design value the (v) referent block restates as numbers
DESIGN_VALUE_KEYS = (BACH_CHANGE, "engine_whole_piece_change", "nominal_change_by_period", "worked_examples")
# definition -> the tokens the census implements, each read from the module that implements it (never retyped)
SCALAR_DEFINITIONS: dict[str, tuple[str, ...]] = {
    "reoctave_population": (seats.DEFINITIONS["reoctave_population"],),
    "later_window_comparator": (seats.DEFINITIONS["later_window_comparator"],),
    "reentry_reach": (solo.REENTRY_REACH,), "turn_ratio": roles.TURN_RATIOS,
    "trade_clock_stop": trade.TRADE_CLOCK_STOPS}
# a LISTED definition: the census stages every token, so the registration names all of them, once each
STAGED_DEFINITIONS: dict[str, tuple[str, ...]] = {
    "halving_roles": roles.HALVING_ROLES, "rate_scope": roles.RATE_SCOPES, "arch_nearest_set": arch.ARCH_NEAREST_SETS}
ITEMS: tuple[Item, ...] = (*ladder.ITEMS, *seats.ITEMS, *solo.ITEMS, *trade.ITEMS, *arch.ITEMS, *candidates.ITEMS)
PREDICTIONS, NEGATIVE = "predictions.yaml", "negative_results.yaml"
KIND_BAND, KIND_STOP = "band", "stop"
TRADE_CLOCK_STOP = "trade_clock_stop"
STOP_FIRES, STOP_HOLDS = "fires", "holds"
P4_PENDING, P4_CLEAR, P4_OPERATOR = "pending P4", "clear", "hard stop: to the operator"

Band = tuple[float | None, float | None, str]   # low, high, the band as the design writes it


@dataclass(frozen=True)
class Registration:
    sha256: str
    referent_genre: str
    referent_seeds: tuple[int, ...]
    p4_approved: tuple[int, ...] | None       # None = the P4 prelude baseline hearing has not happened (R10)
    bands: Mapping[str, Band]
    no_prior: Mapping[str, str]
    design_values: Mapping[str, str]     # CITATIONS: staged beside the census's own numbers
    trade_referent: Mapping[str, float]       # q10, median, q90: the (v) stop's numbers
    seed_rule: seedset.SeedSetRule
    hard_stop_rule: str


@dataclass(frozen=True)
class Measured:
    """One plan's contribution: its identity, how far it built, and every item's rows for it."""
    key: PlanKey
    drawn_key: str | None
    stage_reached: str
    refusal: Mapping[str, object] | None
    rows: Mapping[str, list[dict[str, object]]]   # artefact -> rows
    props: list[dict[str, object]]                # item (viii)'s own plan properties
    checked_bars: int | None                      # device_blocks self-check (c)'s body bars; None off device_schedule
    checked_by_cause: Mapping[str, int] | None    # the same bars per owner cause; None off device_schedule


# --- the registration, read first and whole -------------------------------------------------------------------------

def registration(topic: Path) -> Registration:
    """The topic's pre-registration, every block key-checked and every definition token one the code implements."""
    body = pre.read(topic, schema=SCHEMA, version=VERSION, keys=TOP_KEYS)
    where = str(topic / pre.REGISTRATION_FILE)
    assert pre.integer(body, "voices", where=where) == VOICES, f"{where}: this census is the N={VOICES} one"
    pre.text(body, "source_bands", where=where)
    referent = pre.exact(body["referent"], REFERENT_KEYS, where=f"{where}: referent")
    seeds = pre.integers(referent, "seeds", where=f"{where}: referent")
    p4 = None if referent["p4_approved"] is None else pre.integers(
        referent, "p4_approved", where=f"{where}: referent", empty=True)
    assert p4 is None or set(p4) <= set(seeds), (
        f"{where}: referent.p4_approved {list(p4 or ())} names seeds outside the referent {list(seeds)}; the P4 "
        f"hearing approves referent seeds, or it is null (not heard yet)")
    design = _texts(body, "design_values", DESIGN_VALUE_KEYS, where=where)
    numbers = trade.referent_of(body[trade.REFERENT], where=f"{where}: {trade.REFERENT}")
    restated = pre.text(pre.mapping(body, trade.REFERENT, where=where), "as_written", where=where)
    assert restated == design[BACH_CHANGE], (
        f"{where}: {trade.REFERENT}.as_written {restated!r} is not design_values.{BACH_CHANGE} "
        f"{design[BACH_CHANGE]!r}; the numbers restate that design value and cannot drift from it")
    _definitions(body["definitions"], where=f"{where}: definitions")
    return Registration(
        sha256=file_sha256(path=topic / pre.REGISTRATION_FILE),
        referent_genre=pre.text(referent, "genre", where=f"{where}: referent"), referent_seeds=seeds,
        p4_approved=p4, bands=_bands(body["bands"], where=f"{where}: bands"),
        no_prior=_texts(body, "no_prior", NO_PRIOR_KEYS, where=where), design_values=design,
        trade_referent=numbers,
        seed_rule=seedset.seed_set_rule(body["seed_set"], where=f"{where}: seed_set"),
        hard_stop_rule=pre.text(body, "hard_stop_rule", where=where))


def _texts(body: Mapping[str, object], key: str, keys: Sequence[str], *, where: str) -> dict[str, str]:
    pre.exact(body[key], keys, where=f"{where}: {key}")
    return pre.strings(body, key, where=where)


def _bands(raw: object, *, where: str) -> dict[str, Band]:
    block = pre.exact(raw, BANDS, where=where)
    return {name: _band(block[name], where=f"{where}.{name}") for name in BANDS}


def _band(raw: object, *, where: str) -> Band:
    row = pre.exact(raw, BAND_KEYS, where=where)
    low, high = pre.bound(row, "low", where=where), pre.bound(row, "high", where=where)
    assert low is not None or high is not None, f"{where}: names neither bound; a no-prior item goes in no_prior"
    assert low is None or high is None or low <= high, f"{where}: band [{low}, {high}] is empty"
    return low, high, pre.text(row, "as_written", where=where)


def _definitions(raw: object, *, where: str) -> None:
    """Every definition token is one the census implements; a listed one names exactly what it stages."""
    got = pre.exact(raw, (*SCALAR_DEFINITIONS, *STAGED_DEFINITIONS), where=where)
    for key, allowed in SCALAR_DEFINITIONS.items():
        pre.one_of(got, key, allowed=allowed, where=where)
    for key, staged in STAGED_DEFINITIONS.items():
        tokens = got[key]
        assert isinstance(tokens, list) and tokens, (
            f"{where}: `{key}` must list the tokens the census stages, got {tokens!r}")
        for i, token in enumerate(tokens):
            pre.one_of({key: token}, key, allowed=staged, where=f"{where}: {key}[{i}]")
        assert sorted(tokens) == sorted(staged), (
            f"{where}: `{key}` is {tokens}; the census stages exactly {list(staged)}, so the registration names each "
            f"of them once")


def check_population(reg: Registration, plans: Sequence[PlanKey], *, where: str) -> None:
    """The population builds every seed the registration speaks for, at its seed-drawn key (sec 5.5)."""
    drawn = {(genre, seed) for genre, seed, home_key in plans if home_key is None}
    for what, seeds in (("referent seeds", reg.referent_seeds), ("seed_set base seeds", reg.seed_rule.base)):
        missing = [seed for seed in seeds if (reg.referent_genre, seed) not in drawn]
        assert not missing, (
            f"{where}: the registration's {what} {missing} of {reg.referent_genre!r} are not in the plan population "
            f"at their seed-drawn key (home_key null). The census speaks for them, so the population builds them")


# --- building and measuring -----------------------------------------------------------------------------------------

def measured(read: PlanRead) -> Measured:
    """Every item's rows for one plan, the seed set's plan properties, and the proved body bars."""
    found = (device_blocks(read, clock=head_clock(devices=recipes().devices))
             if read.stage_reached == DONE and isinstance(read.model, DeviceScheduleModel) else None)
    return Measured(key=(read.genre, read.seed, read.home_key),
                    drawn_key=None if read.brief is None else read.brief.home_key, stage_reached=read.stage_reached,
                    refusal=None if read.refusal is None else dataclasses.asdict(read.refusal),
                    rows={item.artefact: item.measure(read) for item in ITEMS}, props=seedset.measure(read),
                    checked_bars=None if found is None else found.checked_bars,
                    checked_by_cause=None if found is None else dict(found.checked_by_cause))


def _timed(key: PlanKey) -> tuple[Measured, float, float]:
    started = time.perf_counter()
    read = plan_read(*key)
    built = time.perf_counter()
    return measured(read), built - started, time.perf_counter() - built


def run(plans: Sequence[PlanKey]) -> list[Measured]:
    """Every plan built once, in population order; the first plan of each genre first, timed and printed."""
    done: dict[PlanKey, Measured] = {}
    firsts: dict[str, PlanKey] = {}
    for key in plans:
        firsts.setdefault(key[0], key)
    for genre, key in firsts.items():
        done[key], plan_s, items_s = _timed(key)
        print(f"timing  {genre} seed {key[1]}: plan {plan_s:.2f}s, items {items_s:.2f}s", flush=True)
    for n, key in enumerate(plans, 1):
        if key not in done:
            done[key] = _timed(key)[0]
        print(f"[{n}/{len(plans)}] {key[0]} {key[1]}: {done[key].stage_reached}", flush=True)
    return [done[key] for key in plans]


# --- the staged tables ----------------------------------------------------------------------------------------------

def tables(got: Sequence[Measured]) -> dict[str, list[dict[str, object]]]:
    return {item.artefact: [row for m in got for row in m.rows[item.artefact]] for item in ITEMS}


def refused(got: Sequence[Measured]) -> list[dict[str, object]]:
    return [{"genre": m.key[0], "seed": m.key[1], "home_key": m.key[2], **m.refusal} for m in got if m.refusal]


def _band_row(name: str, value: float | None, band: Band, **extra: object) -> dict[str, object]:
    low, high, as_written = band
    return {"kind": KIND_BAND, "name": name, "as_written": as_written, "low": low, "high": high, "value": value,
            "verdict": pre.band_verdict(value, low, high), **extra}


def _p4(reg: Registration, relaxed_seeds: Sequence[int]) -> dict[str, object]:
    """R10: a relaxation on a seed the P4 prelude baseline approved goes to the operator; unheard, it is pending."""
    if reg.p4_approved is None:
        return {"approved": None, "relaxed_on_approved": None, "verdict": P4_PENDING}
    hit = sorted(set(relaxed_seeds) & set(reg.p4_approved))
    return {"approved": list(reg.p4_approved), "relaxed_on_approved": hit, "verdict": P4_OPERATOR if hit else P4_CLEAR}


def predictions(reg: Registration, summaries: Mapping[str, Mapping[str, object]],
                stop: Mapping[str, object]) -> list[dict[str, object]]:
    """One row per registered band, then the (v) stop. A band that binds EVERY seed of its population is
    unmeasured while any of them is: a referent seed with no spun window (a refused plan) leaves the relaxation
    count unmeasured, and a refused prelude_arch plan the octave-move minimum (the band binds every arch seed,
    each of which has a bass-led SPIN segment by construction, build plan sec 3 (vi)). An unmeasured value is in
    no band; the count over the measured seeds is staged beside it."""
    pooled = summaries[seats.ARTEFACT]["pooled_dp"]
    ref = seats.referent_relaxations(summaries[seats.ARTEFACT], genre=reg.referent_genre, seeds=reg.referent_seeds)
    moves = summaries[arch.ARTEFACT]
    return [
        _band_row(REOCTAVE, pooled["reoctave_share"], reg.bands[REOCTAVE], genres=pooled["genres"],
                  windows=pooled["windows"], reoctave=pooled["reoctave"]),
        _band_row(RELAXATIONS, None if ref["missing"] else ref["relaxed"], reg.bands[RELAXATIONS],
                  referent=f"{reg.referent_genre} {list(reg.referent_seeds)}", relaxed_on_measured=ref["relaxed"],
                  relaxed_seeds=ref["relaxed_seeds"], missing=ref["missing"], p4=_p4(reg, ref["relaxed_seeds"])),
        _band_row(ARCH_MOVES, None if moves["refused_seeds"] else moves["min_octave_moves"], reg.bands[ARCH_MOVES],
                  min_on_measured=moves["min_octave_moves"],
                  seeds_with_bass_led_spin=moves["seeds_with_bass_led_spin"],
                  seeds_without_move=moves["seeds_without_move"], refused_seeds=moves["refused_seeds"]),
        {"kind": KIND_STOP, "name": TRADE_CLOCK_STOP, "verdict": STOP_FIRES if stop["fires"] else STOP_HOLDS, **stop}]


def design_values(reg: Registration, trade_rows: Sequence[Mapping[str, object]],
                  stop: Mapping[str, object]) -> dict[str, dict[str, object]]:
    """Each quoted design value BESIDE the census's own number for it: the registration's rule is that a
    difference is a discrepancy to report, never a pass or a fail. The worked examples are pinned by a test
    (`plan_census_trade_roles_test`), not measured over plans, so they carry no staged number."""
    compared = trade.design_comparison(trade_rows, genre=reg.referent_genre)
    staged = {BACH_CHANGE: {key: stop[key] for key in ("plans_trading", "q10_covered_count", "median_outside_count",
                                                       "q90_covered_count")},
              "engine_whole_piece_change": compared["realised_whole_piece_chain"],
              "nominal_change_by_period": compared["press_whole_piece_chain_median_by_period"],
              "worked_examples": None}
    return {name: {"quoted": text, "genre": reg.referent_genre, "staged": staged[name]}
            for name, text in reg.design_values.items()}


def negatives(summaries: Mapping[str, Mapping[str, object]], got: Sequence[Measured]) -> dict[str, object]:
    """Every item's RECORDED self-check failure (a summary's `negative_results`), and every refused plan."""
    return {"negative_results": [{"artefact": artefact, **entry} for artefact, summary in summaries.items()
                                 for entry in summary.get("negative_results", [])],
            "refused": refused(got)}


def _write(topic: Path, name: str, data: object) -> None:
    topic.mkdir(parents=True, exist_ok=True)
    (topic / name).write_text(yaml.safe_dump(data, sort_keys=False, width=120, allow_unicode=False), encoding="utf-8")


def staged(reg: Registration, got: Sequence[Measured]) -> dict[str, dict[str, object]]:
    """Every artefact but the provenance, file name -> content, computed WHOLE before a byte is written: a stop
    raised while computing one (the seed set's unmet property, say) leaves the topic as the last run left it."""
    rows = tables(got)
    summaries = {item.artefact: item.summarise(rows[item.artefact]) for item in ITEMS}
    out: dict[str, dict[str, object]] = {item.artefact: {"summary": summaries[item.artefact], "rows": rows[item.artefact]}
                              for item in ITEMS}
    stop = trade.trade_clock_stop(rows[trade.TRADE_CLOCK_ARTEFACT], referent=reg.trade_referent,
                                  genre=reg.referent_genre)
    out[PREDICTIONS] = {"hard_stop_rule": reg.hard_stop_rule, "rows": predictions(reg, summaries, stop),
                        "no_prior": dict(reg.no_prior),
                        "design_values": design_values(reg, rows[trade.TRADE_CLOCK_ARTEFACT], stop)}
    out[NEGATIVE] = negatives(summaries, got)
    joined = seedset.seed_rows(props=[p for m in got for p in m.props], solo_rows=rows[solo.ARTEFACT],
                               trade_rows=rows[trade.TRADE_CLOCK_ARTEFACT], genre=reg.referent_genre)
    out[seedset.ARTEFACT] = seedset.seed_set(rows=joined, rule=reg.seed_rule, genre=reg.referent_genre)
    return out


def provenance(topic: Path, reg: Registration, got: Sequence[Measured], population_sha256: str) -> dict[str, object]:
    """The run's provenance record, its draw path ASSERTED clean over the whole import closure; nothing written."""
    checked = [m.checked_bars for m in got if m.checked_bars is not None]
    by_cause = sum((Counter(m.checked_by_cause) for m in got if m.checked_by_cause is not None), Counter())
    plans = [{"genre": m.key[0], "seed": m.key[1], "home_key": m.key[2], "key": m.drawn_key,
              "stage_reached": m.stage_reached} for m in got]
    return plan_provenance(
        topic, tool=TOOL, registration_sha256=reg.sha256, population_sha256=population_sha256, plans=plans,
        refused=refused(got), cross_checks={"owner_bars_checked": sum(checked),
                                            "owner_bars_by_cause": dict(sorted(by_cause.items())),
                                            "device_plans_proved": len(checked)},
        exclude=(DEFAULT_TOPIC,), extra={"artefacts": artefact_names()})


def stage(topic: Path, artefacts: Mapping[str, Mapping[str, object]], record: Mapping[str, object]) -> None:
    """Write one run, whole: the previous provenance goes FIRST (a write failing part-way then leaves a topic with
    no provenance, never one pinning a HEAD to tables it did not write), every table next, the provenance LAST."""
    assert sorted([*artefacts, PROVENANCE_FILE]) == sorted(artefact_names()), (
        f"stage: the run staged {list(artefacts)}; the census writes {artefact_names()}")
    (topic / PROVENANCE_FILE).unlink(missing_ok=True)
    for name, data in artefacts.items():
        _write(topic, name, data)
    write_plan_provenance(topic, record)


def artefact_names() -> list[str]:
    """Every file the census writes, each once: an Item cannot overwrite another's table or an input."""
    names = [item.artefact for item in ITEMS] + [seedset.ARTEFACT, PREDICTIONS, NEGATIVE, PROVENANCE_FILE]
    inputs = {pre.REGISTRATION_FILE, POPULATION_FILE}
    assert len(set(names)) == len(names) and not inputs & set(names), f"census artefact names collide: {names}"
    return names


def report(predicted: Sequence[Mapping[str, object]], chosen: Mapping[str, object], got: Sequence[Measured]) -> None:
    for row in predicted:
        detail = (f"{row['median_outside_count']}/{row['plans_trading']} trading plans outside"
                  if row["kind"] == KIND_STOP else f"{row['value']}  [{row['low']}, {row['high']}]")
        print(f"{row['verdict']:>6}  {row['name']}: {detail}")
    print(f"seed set {chosen['genre']}: {chosen['chosen']}  added_for {chosen['added_for']}")
    print(f"plans {len(got)}, refused {len(refused(got))}")


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="S0's N=2 plan census (prelude_voices.md sec 10 S0, items (i)-(viii)).")
    ap.add_argument("--topic", type=Path, default=DEFAULT_TOPIC,
                    help="the folder holding preregistration.yaml and plan_population.yaml, which receives the "
                         "artefacts (default data/mined/nvoice/plan_census_2v)")
    topic = ap.parse_args(argv).topic.resolve()
    artefact_names()
    reg = registration(topic)   # FIRST: a registration the code does not implement stops the run before any plan
    plans = load_plan_population(topic)
    check_population(reg, plans, where=str(topic / POPULATION_FILE))
    plan_draw_state(topic, exclude=(DEFAULT_TOPIC,))   # a dirty draw path refuses before a single plan is built
    started = time.perf_counter()
    got = run(plans)
    artefacts = staged(reg, got)
    record = provenance(topic, reg, got, file_sha256(path=topic / POPULATION_FILE))
    stage(topic, artefacts, record)
    report(artefacts[PREDICTIONS]["rows"], artefacts[seedset.ARTEFACT], got)
    print(f"elapsed {time.perf_counter() - started:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
