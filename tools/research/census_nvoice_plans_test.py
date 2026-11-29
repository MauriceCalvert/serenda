"""tools/research/census_nvoice_plans: the plan census CLI's registration reader, population check, predictions and staging.

No compose. Every registration fixture is a TEMP COPY of the live `plan_census_2v/preregistration.yaml` with one
edit, so a fixture cannot drift from the file it stands for; no genre is named here (M010) -- the referent genre
is the registration's own. Falsifiers (E007), each REFUSED:
- a wrong schema, version or voice count; a missing or an unknown key, at the top and inside a block;
- a string or bool bound, a band with neither bound or an empty one;
- a definition token the code does not implement (scalar, a listed element, and a list naming less than the
  census stages); the (v) referent restated differently from its design value, or malformed;
- `p4_approved` neither null nor a subset of the referent seeds; a repeated seed; a malformed seed-set rule;
- referent or base seeds the population does not build at their seed-drawn key;
- two census artefacts, or an artefact and an input, with one name; a staged run missing an artefact;
- a dirty draw path, before the first plan (the preflight) and after the last (the record), each before a byte
  of the topic is written.
The band verdict FLIPS when only the temp copy's band is edited: the verdict follows the data. The registration
is read FIRST: a bad one stops `main` before a single plan is built. A band binding every seed of its population
is unmeasured (in no band) while one of them refused.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import census_nvoice_plans as cnp  # noqa: E402
import nvoice_code_state as cs  # noqa: E402
import nvoice_preregistration as pre  # noqa: E402
from nvoice_plan_population_load import POPULATION_FILE, load_plan_population  # noqa: E402
from nvoice_plan_read import DONE, STAGES, PlanRead, Refusal  # noqa: E402
from common.constants_texture import OWNER_CAUSE_PEDAL, OWNER_CAUSE_SOLO, OWNER_CAUSE_SWAP_TURN  # noqa: E402

Edit = Callable[[dict], None]


def _live() -> dict:
    return yaml.safe_load((cnp.DEFAULT_TOPIC / pre.REGISTRATION_FILE).read_text(encoding="utf-8"))


def _topic(tmp_path: Path, edit: Edit | None = None, population: dict | None = None) -> Path:
    """A temp topic: the live registration with `edit` applied, and the live population unless one is given."""
    raw = _live()
    if edit is not None:
        edit(raw)
    (tmp_path / pre.REGISTRATION_FILE).write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    pop = population if population is not None else yaml.safe_load(
        (cnp.DEFAULT_TOPIC / POPULATION_FILE).read_text(encoding="utf-8"))
    (tmp_path / POPULATION_FILE).write_text(yaml.safe_dump(pop, sort_keys=False), encoding="utf-8")
    return tmp_path


def _set(path: str, value: object) -> Edit:
    """An edit setting the dotted `path` (`bands.reoctave_share.high`) to `value`."""
    *head, last = path.split(".")

    def edit(raw: dict) -> None:
        for key in head:
            raw = raw[key]
        raw[last] = value
    return edit


def _drop(path: str) -> Edit:
    *head, last = path.split(".")

    def edit(raw: dict) -> None:
        for key in head:
            raw = raw[key]
        del raw[last]
    return edit


# --- the registration: the live one reads, and every malformed copy is refused ------------------------------------

def check_a_temp_copy_of_the_live_registration_reads(tmp_path: Path) -> None:
    reg = cnp.registration(_topic(tmp_path))
    live = _live()
    assert reg.referent_genre == live["referent"]["genre"] and list(reg.referent_seeds) == live["referent"]["seeds"]
    approved = live["referent"]["p4_approved"]
    assert reg.p4_approved == (None if approved is None else tuple(approved))
    assert set(reg.bands) == set(cnp.BANDS) and len(reg.sha256) == 64
    assert reg.trade_referent == {q: live["trade_clock_referent"][q] for q in ("q10", "median", "q90")}


@pytest.mark.parametrize(("edit", "message"), [
    (_set("schema", "nvoice_plan_census_preregistration_v2"), "this tool implements"),
    (_set("version", 2), "this tool implements"),
    (_set("voices", 3), "this census is the N=2 one"),
    (_drop("no_prior"), r"missing keys \['no_prior'\]"),
    (_set("extra_block", 1), r"unknown keys \['extra_block'\]"),
    (_drop("no_prior.ladder"), r"missing keys \['ladder'\]"),
    (_set("no_prior.ladder", 3), "are not text"),
    (_drop("design_values.worked_examples"), r"missing keys \['worked_examples'\]"),
    (_set("bands.reoctave_share.high", "0.05"), "must be a number or null"),
    (_set("bands.reoctave_share.high", True), "must be a number or null"),
    (_set("bands.arch_octave_moves_per_seed.low", None), "names neither bound"),
    (_set("bands.relaxations_on_referent.low", 1), "is empty"),
    (_drop("bands.reoctave_share.as_written"), r"missing keys \['as_written'\]"),
    (_set("bands.new_band", {"low": 0, "high": 1, "as_written": "x"}), r"unknown keys \['new_band'\]"),
    (_set("definitions.reentry_reach", "walk_seat_mean"), "this tool implements"),
    (_set("definitions.trade_clock_stop", "median_outside_range_on_any"), "this tool implements"),
    (_set("definitions.rate_scope", ["whole_piece_chain", "bar_chain"]), "this tool implements"),
    (_set("definitions.rate_scope", ["whole_piece_chain"]), "stages exactly"),
    (_set("definitions.halving_roles", ["pre_migrate", "pre_migrate"]), "stages exactly"),
    (_set("definitions.arch_nearest_set", "dp_candidates"), "must list the tokens"),
    (_drop("definitions.turn_ratio"), r"missing keys \['turn_ratio'\]"),
    (_set("trade_clock_referent.as_written", ".10/.32/.65"), "cannot drift"),
    (_set("trade_clock_referent.median", ".32"), "must be a number"),
    (_set("trade_clock_referent.median", 0.9), "is not ordered"),
    (_set("referent.p4_approved", [99]), "names seeds outside the referent"),
    (_set("referent.p4_approved", "yes"), "must be a list"),
    (_set("referent.seeds", [1, 1]), "distinct integers"),
    (_set("referent.seeds", [1, True]), "distinct integers"),
    (_set("seed_set.fill", "highest_seed"), "this tool implements"),
    (_set("seed_set.min_solo", -1), "a count of seeds"),
    (_set("hard_stop_rule", ""), "non-empty text"),
])
def check_a_malformed_registration_is_refused(tmp_path: Path, edit: Edit, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        cnp.registration(_topic(tmp_path, edit))


def check_p4_approved_may_name_referent_seeds_or_none(tmp_path: Path) -> None:
    seeds = _live()["referent"]["seeds"]
    assert cnp.registration(_topic(tmp_path, _set("referent.p4_approved", seeds[:2]))).p4_approved == tuple(seeds[:2])
    assert cnp.registration(_topic(tmp_path, _set("referent.p4_approved", []))).p4_approved == ()


# --- the population must build what the registration speaks for -----------------------------------------------------

def check_the_population_must_build_the_referent_and_base_seeds_at_their_drawn_key(tmp_path: Path) -> None:
    reg = cnp.registration(_topic(tmp_path))
    genre, seeds = reg.referent_genre, reg.referent_seeds
    everything = tuple((genre, seed, None) for seed in sorted({*seeds, *reg.seed_rule.base}))
    cnp.check_population(reg, everything, where="fixture")
    with pytest.raises(AssertionError, match=rf"referent seeds \[{seeds[-1]}\]"):
        cnp.check_population(reg, tuple(k for k in everything if k[1] != seeds[-1]), where="fixture")
    forced = tuple((g, s, "C" if s == seeds[0] else k) for g, s, k in everything)
    with pytest.raises(AssertionError, match="seed-drawn key"):
        cnp.check_population(reg, forced, where="fixture")
    wider = cnp.registration(_topic(tmp_path, _set("seed_set.base", [*seeds, 999])))
    with pytest.raises(AssertionError, match=r"seed_set base seeds \[999\]"):
        cnp.check_population(wider, everything, where="fixture")


# --- predictions: the verdict follows the registration ---------------------------------------------------------------

STOP = {"rule": "median_outside_range_on_majority", "referent": {"q10": 0.09, "median": 0.32, "q90": 0.65},
        "plans_trading": 3, "median_outside_count": 2, "fires": True, "median_outside": [],
        "q10_covered_count": 1, "q90_covered_count": 3}


def _summaries(reg: cnp.Registration, *, share: float = 0.02, relaxed: dict[int, int] | None = None,
               moves: int | None = 1, arch_refused: list[int] | None = None) -> dict[str, dict]:
    per_seed = {seed: {"relaxed": (relaxed or {}).get(seed, 0)} for seed in reg.referent_seeds}
    return {cnp.seats.ARTEFACT: {"pooled_dp": {"reoctave_share": share, "genres": [reg.referent_genre],
                                               "windows": 100, "reoctave": 2},
                                 "by_genre_seed": {reg.referent_genre: per_seed}},
            cnp.arch.ARTEFACT: {"min_octave_moves": moves, "seeds_with_bass_led_spin": 1, "seeds_without_move": [],
                                "refused_seeds": arch_refused or []}}


def _verdicts(reg: cnp.Registration, **kw: object) -> dict[str, str]:
    return {row["name"]: row["verdict"] for row in cnp.predictions(reg, _summaries(reg, **kw), STOP)}


def check_a_band_flips_when_only_the_temp_copy_is_edited(tmp_path: Path) -> None:
    live = cnp.registration(_topic(tmp_path))
    assert _verdicts(live) == {cnp.REOCTAVE: pre.IN_BAND, cnp.RELAXATIONS: pre.IN_BAND, cnp.ARCH_MOVES: pre.IN_BAND,
                               cnp.TRADE_CLOCK_STOP: cnp.STOP_FIRES}
    tight = cnp.registration(_topic(tmp_path, _set("bands.reoctave_share.high", 0.0)))
    assert _verdicts(tight)[cnp.REOCTAVE] == pre.OUT_OF_BAND, "the same 0.02, a band of <= 0"
    higher = cnp.registration(_topic(tmp_path, _set("bands.arch_octave_moves_per_seed.low", 2)))
    assert _verdicts(higher)[cnp.ARCH_MOVES] == pre.OUT_OF_BAND


def check_an_unmeasured_value_is_in_no_band(tmp_path: Path) -> None:
    reg = cnp.registration(_topic(tmp_path))
    assert _verdicts(reg, share=None, moves=None)[cnp.REOCTAVE] == pre.OUT_OF_BAND
    summaries = _summaries(reg)
    del summaries[cnp.seats.ARTEFACT]["by_genre_seed"][reg.referent_genre][reg.referent_seeds[0]]
    row = cnp.predictions(reg, summaries, STOP)[1]
    assert (row["value"], row["verdict"], row["missing"]) == (None, pre.OUT_OF_BAND, [reg.referent_seeds[0]])


def check_a_refused_arch_seed_leaves_the_octave_move_band_unmeasured(tmp_path: Path) -> None:
    """The band binds EVERY arch seed: 3 moves on the seeds that built say nothing of the one that refused."""
    reg = cnp.registration(_topic(tmp_path))
    row = cnp.predictions(reg, _summaries(reg, moves=3, arch_refused=[7]), STOP)[2]
    assert (row["name"], row["value"], row["verdict"]) == (cnp.ARCH_MOVES, None, pre.OUT_OF_BAND)
    assert (row["min_on_measured"], row["refused_seeds"]) == (3, [7])
    measured = cnp.predictions(reg, _summaries(reg, moves=3), STOP)[2]
    assert (measured["value"], measured["verdict"]) == (3, pre.IN_BAND)


def check_a_relaxation_on_a_p4_approved_seed_goes_to_the_operator(tmp_path: Path) -> None:
    reg = cnp.registration(_topic(tmp_path, _set("referent.p4_approved", None)))
    first, second = reg.referent_seeds[:2]
    row = cnp.predictions(reg, _summaries(reg, relaxed={first: 2}), STOP)[1]
    assert (row["value"], row["verdict"], row["p4"]["verdict"]) == (2, pre.OUT_OF_BAND, cnp.P4_PENDING)
    approved = cnp.registration(_topic(tmp_path, _set("referent.p4_approved", [first])))
    assert cnp.predictions(approved, _summaries(approved, relaxed={first: 2}), STOP)[1]["p4"] == {
        "approved": [first], "relaxed_on_approved": [first], "verdict": cnp.P4_OPERATOR}
    assert cnp.predictions(approved, _summaries(approved, relaxed={second: 1}), STOP)[1]["p4"]["verdict"] == cnp.P4_CLEAR


def check_the_stop_row_carries_the_stop_and_its_verdict(tmp_path: Path) -> None:
    reg = cnp.registration(_topic(tmp_path))
    row = cnp.predictions(reg, _summaries(reg), {**STOP, "fires": False})[-1]
    assert (row["kind"], row["name"], row["verdict"], row["plans_trading"]) == (
        cnp.KIND_STOP, cnp.TRADE_CLOCK_STOP, cnp.STOP_HOLDS, 3)


def check_every_quoted_design_value_is_staged_beside_the_census_number(tmp_path: Path) -> None:
    """The registration's rule: a design value is a CITATION, and a difference from a staged number is a
    discrepancy to REPORT. So every quoted value appears in predictions.yaml with the census's own number."""
    reg = cnp.registration(_topic(tmp_path))
    row = {"genre": reg.referent_genre, "seed": 1, "trades": True,
           "realised": {"whole_piece_chain": {"rate": 0.2}},
           "rates": [{"P": 4, "halving": "press", "whole_piece_chain": {"rate": 0.25}}]}
    got = cnp.design_values(reg, [row], STOP)
    assert set(got) == set(reg.design_values) and all(got[k]["quoted"] == reg.design_values[k] for k in got)
    assert got["engine_whole_piece_change"]["staged"]["by_seed"] == {1: 0.2}
    assert got["nominal_change_by_period"]["staged"][4] == 0.25
    assert got[cnp.BACH_CHANGE]["staged"]["q90_covered_count"] == STOP["q90_covered_count"]
    assert got["worked_examples"]["staged"] is None, "pinned by a test, never measured over plans"


# --- the run: registration first, every plan measured, nothing overwritten ----------------------------------------------

def _no_plans(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    calls: list[tuple] = []
    monkeypatch.setattr(cnp, "plan_read", lambda *key: calls.append(key))
    return calls


def check_a_bad_registration_stops_main_before_any_plan_is_built(tmp_path: Path, monkeypatch) -> None:
    calls = _no_plans(monkeypatch)
    with pytest.raises(AssertionError, match="this tool implements"):
        cnp.main(["--topic", str(_topic(tmp_path, _set("version", 2)))])
    assert calls == [] and not (tmp_path / cnp.PREDICTIONS).exists()


def check_a_population_missing_the_referent_stops_main_before_any_plan_is_built(tmp_path: Path, monkeypatch) -> None:
    calls = _no_plans(monkeypatch)
    genre = _live()["referent"]["genre"]
    population = {"schema": "nvoice_plan_population", "version": 1,
                  "plans": [{"genre": genre, "seeds": {"first": 1, "last": 1}, "home_key": None}]}
    with pytest.raises(AssertionError, match="are not in the plan population"):
        cnp.main(["--topic", str(_topic(tmp_path, population=population))])
    assert calls == []
    assert load_plan_population(tmp_path) == ((genre, 1, None),)


def _dirty() -> dict[str, object]:
    return cs.code_record(head="h", dirty=["src/driver.py"], closure=["src/driver.py"], scan_roots=("src",),
                          data_roots=("data",))


def check_a_dirty_draw_path_stops_main_before_any_plan_is_built(tmp_path: Path, monkeypatch) -> None:
    """The preflight: the real `assert_head` over a dirty state, before the first `plan_read`."""
    calls = _no_plans(monkeypatch)
    monkeypatch.setattr(cnp, "plan_draw_state", lambda topic, **kw: cs.assert_head(_dirty()))
    with pytest.raises(AssertionError, match="not built by HEAD"):
        cnp.main(["--topic", str(_topic(tmp_path))])
    assert calls == [] and not (tmp_path / cnp.PREDICTIONS).exists()


def check_a_draw_path_dirtied_during_the_run_writes_nothing(tmp_path: Path, monkeypatch) -> None:
    """The record is built, and its draw path asserted, BEFORE a byte is written: a refusal after the run leaves
    the previous run's tables and provenance together."""
    topic = _topic(tmp_path)
    (topic / cnp.PROVENANCE_FILE).write_text("previous run", encoding="utf-8")
    tables = [name for name in cnp.artefact_names() if name != cnp.PROVENANCE_FILE]
    monkeypatch.setattr(cnp, "plan_draw_state", lambda topic, **kw: {})
    monkeypatch.setattr(cnp, "run", lambda plans: [])
    monkeypatch.setattr(cnp, "staged", lambda reg, got: {name: {} for name in tables})
    monkeypatch.setattr(cnp, "plan_provenance", lambda topic, exclude, **kw: cs.plan_provenance_record(
        state=_dirty(), measurement=[], **kw))
    with pytest.raises(AssertionError, match="not built by HEAD"):
        cnp.main(["--topic", str(topic)])
    assert (topic / cnp.PROVENANCE_FILE).read_text(encoding="utf-8") == "previous run"
    assert not any((topic / name).exists() for name in tables)


def check_stage_writes_every_table_and_the_provenance(tmp_path: Path) -> None:
    tables = [name for name in cnp.artefact_names() if name != cnp.PROVENANCE_FILE]
    (tmp_path / cnp.PROVENANCE_FILE).write_text("previous run", encoding="utf-8")
    cnp.stage(tmp_path, {name: {"table": name} for name in tables}, {"tool": cnp.TOOL})
    assert all(yaml.safe_load((tmp_path / name).read_text(encoding="utf-8")) == {"table": name} for name in tables)
    assert json.loads((tmp_path / cnp.PROVENANCE_FILE).read_text(encoding="utf-8")) == {"tool": cnp.TOOL}


def check_stage_refuses_a_run_missing_an_artefact(tmp_path: Path) -> None:
    tables = [name for name in cnp.artefact_names() if name != cnp.PROVENANCE_FILE]
    (tmp_path / cnp.PROVENANCE_FILE).write_text("previous run", encoding="utf-8")
    with pytest.raises(AssertionError, match="the census writes"):
        cnp.stage(tmp_path, {name: {} for name in tables[1:]}, {"tool": cnp.TOOL})
    assert (tmp_path / cnp.PROVENANCE_FILE).read_text(encoding="utf-8") == "previous run"


def check_a_refused_plan_is_measured_not_raised() -> None:
    refusal = Refusal(stage=STAGES[0], type="AssertionError", message_first_line="no such key", raised_at="src/x.py:1")
    read = PlanRead(genre="fixture", seed=3, home_key=None, stage_reached=STAGES[0], refusal=refusal, brief=None,
                    scoring=None, model=None, pair=None, plan=None, trace=())
    got = cnp.measured(read)
    assert (got.stage_reached, got.checked_bars, got.checked_by_cause, got.props, got.drawn_key) == (
        STAGES[0], None, None, [], None)
    assert set(got.rows) == {item.artefact for item in cnp.ITEMS}
    assert cnp.refused([got]) == [{"genre": "fixture", "seed": 3, "home_key": None, "stage": STAGES[0],
                                   "type": "AssertionError", "message_first_line": "no such key",
                                   "raised_at": "src/x.py:1"}]
    negatives = cnp.negatives({"a.yaml": {"negative_results": [{"check": "c"}]}, "b.yaml": {}}, [got])
    assert negatives["negative_results"] == [{"artefact": "a.yaml", "check": "c"}] and len(negatives["refused"]) == 1


def check_the_provenance_counts_every_proved_body_bar_and_each_cause(tmp_path: Path, monkeypatch) -> None:
    """Self-check (c)'s bars, every owner cause, summed over the device plans; a plan off device_schedule adds none."""
    monkeypatch.setattr(cnp, "plan_provenance", lambda topic, **kw: kw)

    def plan(seed: int, by_cause: dict[str, int] | None) -> cnp.Measured:
        return cnp.Measured(key=("fixture", seed, None), drawn_key=None, stage_reached=DONE, refusal=None, rows={},
                            props=[], checked_bars=None if by_cause is None else sum(by_cause.values()),
                            checked_by_cause=by_cause)
    got = [plan(1, {OWNER_CAUSE_SWAP_TURN: 6, OWNER_CAUSE_PEDAL: 2}), plan(2, None),
           plan(3, {OWNER_CAUSE_SOLO: 3, OWNER_CAUSE_SWAP_TURN: 4})]
    record = cnp.provenance(tmp_path, cnp.registration(_topic(tmp_path)), got, "0" * 64)
    assert record["cross_checks"] == {
        "owner_bars_checked": 15, "device_plans_proved": 2,
        "owner_bars_by_cause": {OWNER_CAUSE_PEDAL: 2, OWNER_CAUSE_SOLO: 3, OWNER_CAUSE_SWAP_TURN: 10}}


def check_artefact_names_never_collide(monkeypatch) -> None:
    names = cnp.artefact_names()
    assert len(names) == len(set(names)) and cnp.PREDICTIONS in names
    monkeypatch.setattr(cnp, "ITEMS", cnp.ITEMS + cnp.ITEMS[:1])
    with pytest.raises(AssertionError, match="collide"):
        cnp.artefact_names()
    monkeypatch.setattr(cnp, "ITEMS", (cnp.Item(artefact=pre.REGISTRATION_FILE, measure=list, summarise=dict),))
    with pytest.raises(AssertionError, match="collide"):
        cnp.artefact_names()
