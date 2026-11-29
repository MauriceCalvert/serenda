"""tools/research/mine_quote_class: the pre-registered 4-voice quote test (ruling Q3).

Falsifiers first (E007): the registration reader is shown REJECTING every malformed or unimplemented
registration, and each measuring piece (grams, generic rule, windows, units, exact test, outcome rule,
placement anchor) against hand-built bars whose answer is known. No corpus is read.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any, Sequence

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_quote_class as mqc  # noqa: E402
import nvoice_corpus as nc  # noqa: E402

_RULE = mqc.GramRule(intervals=4, step_max=2, third_max=4, ioi_decimals=5)
_WINDOWS = mqc.Windows(near_lags=(0, 1, 2), far_first=8, far_last=10)
_MIN_ONSETS = 5
_S16 = 1 / 16
_SHAPE = (0, 4, 2, 7, 5)          # +4 -2 +5 -2: classes (2, -1, 3, -1), non-generic
_SCALE = (0, 2, 4, 5, 7)          # four steps up: generic


def _raw() -> dict[str, Any]:
    path = nc.staged_dir(mqc.TOPIC) / mqc.REGISTRATION_FILE
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _refused(raw: dict[str, Any]) -> None:
    with pytest.raises(AssertionError):
        mqc.parse_registration(raw)


def _cell(role: str, pitches: Sequence[int] = (), onsets: Sequence[float] = (), onset_role: str | None = None) -> nc.VoiceBar:
    return nc.VoiceBar(onsets=tuple(onsets), pitches=tuple(pitches), coverage=1.0 if onsets else 0.0,
                       median=float(pitches[0]) if pitches else None, lo=min(pitches) if pitches else None,
                       hi=max(pitches) if pitches else None, unit_share=1.0, onset_role=onset_role or role,
                       runner=role == nc.ROLE_RUNNER, role=role)


def _figure(role: str, bar: int, shape: Sequence[int], base: int, start: float = 0.0, step: float = _S16) -> nc.VoiceBar:
    return _cell(role, [base + s for s in shape], [bar + start + i * step for i in range(len(shape))])


def _tacet() -> nc.VoiceBar:
    return _cell(nc.ROLE_TACET)


def _table(bars: int, voices: int = 3) -> list[list[nc.VoiceBar]]:
    return [[_tacet() for _ in range(voices)] for _ in range(bars)]


def _units(table: Sequence[Sequence[nc.VoiceBar]], ranks: Sequence[int] = (1,), basis: str = mqc.BASIS_R1) -> list[mqc.Unit]:
    return mqc.piece_units(nc.MovementKey("BWV", "1", 1), table, ranks, basis, _RULE, _WINDOWS, _MIN_ONSETS)


# ---- the registration ------------------------------------------------------------------------------------------

def check_the_staged_registration_reads_as_the_registered_test() -> None:
    reg = mqc.parse_registration(_raw())
    assert reg.members == nc.population("fig4_solo_clean").members and reg.tested_ranks == (1, 2)
    assert reg.gram == _RULE and reg.windows == _WINDOWS and reg.min_onsets == _MIN_ONSETS and reg.alpha == 0.05
    assert reg.reference_ranks == (1,) and set(reg.port_counts) == {0, 1, 2}
    assert reg.port_counts[1]["near_non_generic"] == (7, 91)
    assert set(reg.free_figuration) == set(nc.bwv_keys("534.1 899.1 910.3"))


def check_registration_refuses_a_missing_or_unknown_key() -> None:
    for mutate in (lambda r: r.pop("caveats"), lambda r: r.update(extra=1),
                   lambda r: r["parameters"]["windows"].pop("far_last_offset"),
                   lambda r: r["parameters"]["test"].update(two_sided=True),
                   lambda r: r["parameters"].pop("port_check")):
        raw = _raw()
        mutate(raw)
        _refused(raw)


def check_registration_refuses_a_rule_this_tool_does_not_execute() -> None:
    for section, field, value in (("generic", "rule", "four_steps_or_repeats"), ("test", "alternative", "two_sided"),
                                  ("roles", "basis", "onset"), ("gram", "rhythm_scale", 2),
                                  ("outcome", "inconclusive", ["empty_arm"]), ("port_check", "basis", "r1"),
                                  ("population", "bars", "census_full_bars")):
        raw = _raw()
        raw["parameters"][section][field] = value
        _refused(raw)


def check_registration_refuses_a_population_that_is_not_the_cleaned_fig_solo() -> None:
    mutations = (
        lambda p: p["members"].append(["BWV", "606", 1]),
        lambda p: p["members"].pop(),
        lambda p: p.update(tested_ranks=[0, 1]),       # the soprano is not an inner voice
        lambda p: p.update(tested_ranks=[1, 1]),
        lambda p: p.update(excluded=[["BWV", "606", 1]]),
        lambda p: p.update(voices=3),
        lambda p: p["members"].__setitem__(0, ["BWV", 534, 1]))
    for mutate in mutations:
        raw = _raw()
        mutate(raw["parameters"]["population"])
        _refused(raw)
    raw = _raw()
    raw["parameters"]["sensitivity"]["free_figuration"].append(["BWV", "606", 1])
    _refused(raw)


def check_registration_refuses_bad_windows_alpha_onsets_and_stamp() -> None:
    mutations = (
        lambda p: p["windows"].update(far_first_offset=2),       # overlaps the near lags
        lambda p: p["windows"].update(far_first_offset=11),      # first beyond last
        lambda p: p["windows"].update(near_lags=[0, 0, 1]),
        lambda p: p["test"].update(alpha=1.5),
        lambda p: p["test"].update(alpha=0),
        lambda p: p["roles"].update(companion_min_onsets=4),     # a 4-interval gram needs 5 onsets
        lambda p: p["gram"].update(step_max_semitones=4))
    for mutate in mutations:
        raw = _raw()
        mutate(raw["parameters"])
        _refused(raw)
    raw = _raw()
    raw["corpus"]["derivations"] = []
    _refused(raw)
    raw = _raw()
    raw["written_before_measurement"] = False
    _refused(raw)


def check_registration_refuses_malformed_port_counts_and_predictions() -> None:
    raw = _raw()
    raw["parameters"]["port_check"]["counts"][1]["near"] = [92, 91]
    _refused(raw)
    raw = _raw()
    raw["parameters"]["port_check"]["counts"][1].pop("far")
    _refused(raw)
    raw = _raw()
    raw["predictions"]["target_4v_inner_pooled"]["near_units"] = [300, 50]
    _refused(raw)
    raw = _raw()
    raw["predictions"]["target_4v_inner_pooled"]["outcome"] = "PASS"
    _refused(raw)


# ---- grams, generic rule, windows ------------------------------------------------------------------------------

def check_interval_classes_are_signed_step_third_and_leap() -> None:
    got = [mqc.interval_class(d, _RULE) for d in (0, 1, 2, 3, 4, 5, 12, -1, -2, -3, -4, -5)]
    assert got == [0, 1, 1, 2, 2, 3, 3, -1, -1, -2, -2, -3]


def check_grams_are_transposition_invariant_rhythm_exact_and_need_five_onsets() -> None:
    low, high = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 48), _figure(nc.ROLE_RUNNER, 0, _SHAPE, 67)
    assert set(mqc.bar_grams(low, _RULE)) == set(mqc.bar_grams(high, _RULE)) and len(mqc.bar_grams(low, _RULE)) == 1
    slower = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 48, step=1 / 8)
    assert not set(mqc.bar_grams(slower, _RULE)) & set(mqc.bar_grams(low, _RULE))
    wider = _cell(nc.ROLE_RUNNER, [48, 52, 50, 60, 58], low.onsets)    # +4 -2 +10 -2: same classes, other semitones
    assert set(mqc.bar_grams(wider, _RULE)) == set(mqc.bar_grams(low, _RULE))
    assert mqc.bar_grams(_figure(nc.ROLE_COMPANION, 0, _SHAPE[:4], 60), _RULE) == {}
    six = _figure(nc.ROLE_RUNNER, 0, (*_SHAPE, 9), 60)
    assert len(mqc.bar_grams(six, _RULE)) == 2


def check_generic_is_four_same_direction_steps_and_nothing_else() -> None:
    def gram(shape: Sequence[int]) -> mqc.Gram:
        return next(iter(mqc.bar_grams(_figure(nc.ROLE_RUNNER, 0, shape, 60), _RULE)))
    assert mqc.is_generic(gram(_SCALE)) and mqc.is_generic(gram(tuple(-s for s in _SCALE)))
    assert not mqc.is_generic(gram((0, 0, 0, 0, 0))) and mqc.is_all_repeat(gram((0, 0, 0, 0, 0)))
    assert not mqc.is_generic(gram((0, 2, 0, 2, 0)))          # a turn
    assert not mqc.is_generic(gram((0, 2, 4, 5, 9)))          # steps then a leap
    assert not mqc.is_generic(gram(_SHAPE))


def check_far_window_reads_after_then_before_only_when_after_is_past_the_end() -> None:
    assert mqc.far_window(0, 20, _WINDOWS) == (8, 9, 10)
    assert mqc.far_window(10, 19, _WINDOWS) == (18,)          # partial after-window is still the after-window
    assert mqc.far_window(12, 20, _WINDOWS) == (2, 3, 4)
    assert mqc.far_window(9, 17, _WINDOWS) == (0, 1)          # before-window clipped at bar index 0
    assert mqc.far_window(7, 15, _WINDOWS) == ()              # neither side exists


# ---- units and tallies ----------------------------------------------------------------------------------------

def check_units_are_companion_bars_with_five_onsets_and_a_runner_of_another_line_nearby() -> None:
    table = _table(12)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 72)
    table[1][1] = _figure(nc.ROLE_COMPANION, 1, _SHAPE, 60)           # lag 1 quote: a unit, a hit
    table[1][2] = _figure(nc.ROLE_COMPANION, 1, _SHAPE[:4], 48)       # 4 onsets: not a unit
    table[4][1] = _figure(nc.ROLE_COMPANION, 4, _SHAPE, 60)           # no runner in bars 2..4: not a unit
    table[2][2] = _cell(nc.ROLE_HELD, [48], [2.0])
    units = _units(table, ranks=(1, 2))
    assert [(u.bar, u.rank, u.near_hit, u.near_non_generic) for u in units] == [(1, 1, True, True)]
    table[1][1] = _cell(nc.ROLE_ONSET_RUNNER, table[1][1].pitches, table[1][1].onsets, onset_role=nc.ROLE_RUNNER)
    assert _units(table) == []                                         # R' is never a companion


def check_the_near_window_never_reads_the_tested_lines_own_runner_bars() -> None:
    table = _table(3)
    table[0][1] = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 60)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SCALE, 72)
    table[1][1] = _figure(nc.ROLE_COMPANION, 1, _SHAPE, 60)
    units = _units(table)
    assert len(units) == 1 and not units[0].near_hit


def check_the_role_basis_switches_between_r1_and_onset_roles() -> None:
    table = _table(2)
    table[0][0] = _cell(nc.ROLE_ONSET_RUNNER, [72 + s for s in _SHAPE], [i * _S16 for i in range(5)], onset_role=nc.ROLE_RUNNER)
    table[0][1] = _figure(nc.ROLE_COMPANION, 0, _SHAPE, 60)
    assert _units(table, basis=mqc.BASIS_R1) == []                     # R' is not an R1 runner
    assert [u.near_hit for u in _units(table, basis=mqc.BASIS_ONSET)] == [True]
    with pytest.raises(AssertionError):
        mqc.cell_role(table[0][0], "census")


def check_the_far_arm_holds_only_units_with_runner_grams_in_the_far_window() -> None:
    table = _table(12)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SCALE, 72)
    table[0][1] = _figure(nc.ROLE_COMPANION, 0, _SHAPE, 60)
    table[9][2] = _figure(nc.ROLE_RUNNER, 9, _SHAPE, 48)              # the companion's gram, 9 bars later
    table[3][0] = _figure(nc.ROLE_RUNNER, 3, _SCALE, 72)
    table[3][1] = _figure(nc.ROLE_COMPANION, 3, _SCALE, 60)           # far window is bar 11 only, and it has no runner
    units = {u.bar: u for u in _units(table)}
    assert units[0].far_present and units[0].far_hit and units[0].far_non_generic and not units[0].near_hit
    assert units[3].near_hit and not units[3].near_non_generic and not units[3].far_present
    t = mqc.tally(list(units.values()))
    assert (t.near_units, t.near_hits, t.near_non_generic, t.far_units, t.far_non_generic) == (2, 1, 0, 1, 1)
    assert (t.paired_both, t.paired_near_only, t.paired_far_only, t.paired_neither) == (0, 0, 1, 0)


def check_a_hit_resting_only_on_repeated_notes_is_counted_apart() -> None:
    table = _table(2)
    repeat = (0, 0, 0, 0, 0)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, repeat, 72)
    table[0][1] = _figure(nc.ROLE_COMPANION, 0, repeat, 60)
    (unit,) = _units(table)
    assert unit.near_non_generic and unit.near_repeat_only


# ---- the exact test and the outcome rule --------------------------------------------------------------------------

def check_fisher_greater_matches_hand_computed_hypergeometric_tails() -> None:
    assert mqc.fisher_greater(3, 3, 0, 3) == pytest.approx(1 / 20)        # C(3,3)C(3,0)/C(6,3)
    assert mqc.fisher_greater(2, 3, 1, 3) == pytest.approx(10 / 20)       # (C(3,2)C(3,1) + 1) / 20
    assert mqc.fisher_greater(0, 3, 3, 3) == pytest.approx(1.0)
    assert mqc.fisher_greater(1, 1, 0, 1) == pytest.approx(1 / 2)
    for bad in ((4, 3, 0, 3), (0, 3, -1, 3), (1, 2, 3, 2)):
        with pytest.raises(AssertionError):
            mqc.fisher_greater(*bad)


def check_the_outcome_rule_reads_in_its_registered_order() -> None:
    alpha = 0.05
    assert mqc.decide(0, 0, 0, 5, alpha).reason == mqc.REASON_EMPTY_ARM
    assert mqc.decide(1, 5, 0, 0, alpha).reason == mqc.REASON_EMPTY_ARM
    assert mqc.decide(0, 5, 0, 5, alpha).reason == mqc.REASON_NO_HITS
    thin = mqc.decide(2, 2, 0, 2, alpha)                                    # best possible p = 1/6
    assert (thin.outcome, thin.reason) == (mqc.INCONCLUSIVE, mqc.REASON_MIN_P) and thin.p_min_attainable == pytest.approx(1 / 6)
    strong = mqc.decide(6, 6, 0, 6, alpha)                                  # p = 1/C(12,6)
    assert strong.outcome == mqc.PASS and strong.p == pytest.approx(1 / 924)
    flat = mqc.decide(3, 10, 3, 10, alpha)
    assert (flat.outcome, flat.reason) == (mqc.FAIL, mqc.REASON_FAIL)
    reversed_ = mqc.decide(0, 10, 6, 10, alpha)
    assert reversed_.outcome == mqc.FAIL


# ---- placement anchor ---------------------------------------------------------------------------------------------

def _anchor(table: list[list[nc.VoiceBar]], unit: mqc.Unit) -> mqc.AnchorMatch:
    grams = mqc.gram_table(table, _RULE)
    return mqc.anchor_match(unit.key, table, grams, 1.0, unit, mqc.BASIS_R1, _WINDOWS)


def check_the_anchor_takes_the_smallest_lag_and_names_a_simultaneous_doubling_a_shadow() -> None:
    table = _table(3)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 72)
    table[1][0] = _figure(nc.ROLE_RUNNER, 1, _SHAPE, 72)
    table[1][1] = _figure(nc.ROLE_COMPANION, 1, _SHAPE, 64)
    table[2][1] = _figure(nc.ROLE_RUNNER, 2, _SCALE, 64)
    (unit,) = _units(table)
    match = _anchor(table, unit)
    assert (match.lag, match.metric, match.kind, match.rank_relation, match.handover) == (
        0, "same_position", mqc.PARALLEL_SHADOW, "adjacent", "companion_runs_next_bar")


def check_the_anchor_records_a_displaced_quote_at_its_lag_and_position() -> None:
    table = _table(3)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 72, start=0.5)
    table[2][2] = _figure(nc.ROLE_COMPANION, 2, _SHAPE, 50)
    table[2][1] = _figure(nc.ROLE_COMPANION, 2, _SCALE, 60)
    (unit,) = _units(table, ranks=(2,))
    match = _anchor(table, unit)
    assert (match.lag, match.runner_rank, match.metric, match.rank_relation, match.handover, match.kind) == (
        2, 0, "displaced", "remote", "not", mqc.DISPLACED_QUOTE)


def check_the_anchor_refuses_a_unit_without_a_non_generic_near_hit() -> None:
    table = _table(2)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SCALE, 72)
    table[0][1] = _figure(nc.ROLE_COMPANION, 0, _SCALE, 60)
    (unit,) = _units(table)
    with pytest.raises(AssertionError):
        _anchor(table, unit)


# ---- port check -----------------------------------------------------------------------------------------------

def check_the_port_check_fails_on_any_count_that_differs() -> None:
    table = _table(2)
    table[0][0] = _figure(nc.ROLE_RUNNER, 0, _SHAPE, 72)
    table[0][1] = _figure(nc.ROLE_COMPANION, 0, _SHAPE, 60)
    units = _units(table)
    exact = {1: {"near": (1, 1), "near_non_generic": (1, 1), "far": (0, 0), "far_non_generic": (0, 0)}}
    assert mqc.port_check(units, exact)["reproduces"] is True
    off = copy.deepcopy(exact)
    off[1]["near_non_generic"] = (0, 1)
    assert mqc.port_check(units, off)["reproduces"] is False


# ---- the registration's own gates: anchor block, file, corpus stamp ------------------------------------------

def check_registration_refuses_a_malformed_placement_anchor_block() -> None:
    mutations = (
        lambda raw: raw["placement_anchor"].pop("definition"),
        lambda raw: raw["placement_anchor"].update(when="on PASS"),      # an unknown inner key
        lambda raw: raw["placement_anchor"].update(runs="   "),
        lambda raw: raw["placement_anchor"].update(anchor_is=None))
    for mutate in mutations:
        raw = _raw()
        mutate(raw)
        _refused(raw)
    assert mqc.parse_registration(_raw()).anchor_runs.strip()


def check_reading_the_registration_refuses_a_missing_or_empty_file(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        mqc.read_registration(tmp_path / mqc.REGISTRATION_FILE)
    empty = tmp_path / mqc.REGISTRATION_FILE
    empty.write_text("   \n", encoding="utf-8")
    with pytest.raises(AssertionError):
        mqc.read_registration(empty)


def check_the_corpus_stamp_gate_refuses_another_sample() -> None:
    reg = mqc.parse_registration(_raw())
    registered = dict(reg.corpus)
    mqc.require_registered_corpus(registered, reg)                       # the registered stamp passes
    for wrong in ({**registered, "db_label": "bach.db"},
                  {**registered, "derivations": [*registered["derivations"], "load@2.0.0@2026-09-18T00:00:00"]},
                  {k: v for k, v in registered.items() if k != "schema"}):
        with pytest.raises(AssertionError):
            mqc.require_registered_corpus(wrong, reg)


# ---- what the artefact is allowed to claim --------------------------------------------------------------------

def check_the_window_text_comes_from_the_registration() -> None:
    assert mqc.window_text(_WINDOWS) == "near = lag 0-2 bars, far = 8-10 bars away"
    assert mqc.window_text(mqc.Windows(near_lags=(0,), far_first=4, far_last=4)) == "near = lag 0 bars, far = 4 bars away"
    gapped = mqc.window_text(mqc.Windows(near_lags=(0, 2), far_first=8, far_last=10))
    assert "[0, 2]" in gapped                                            # non-contiguous lags are listed, not spanned


def check_an_inconclusive_negative_claims_only_that_the_sample_cannot_tell() -> None:
    reg = mqc.parse_registration(_raw())
    thin = mqc.Tally(near_units=2, near_hits=2, near_non_generic=2, far_units=2, far_hits=0, far_non_generic=0,
                     near_repeat_only=0, far_repeat_only=0, paired_both=0, paired_near_only=2, paired_far_only=0,
                     paired_neither=0)
    verdict = mqc.decide(thin.near_non_generic, thin.near_units, thin.far_non_generic, thin.far_units, reg.alpha)
    assert verdict.outcome == mqc.INCONCLUSIVE
    text = mqc.negative_result(reg, thin, verdict)
    assert "UNDERPOWERED" in text and "NOT evidence" in text and "no quote class is built" in text
    assert "do not share" not in text                                    # never a measured absence
    assert mqc.window_text(reg.windows) in text
    failed = mqc.decide(3, 10, 3, 10, reg.alpha)
    absence = mqc.negative_result(reg, thin, failed)
    assert "do not share" in absence and "UNDERPOWERED" not in absence
    assert mqc.negative_result(reg, thin, mqc.decide(6, 6, 0, 6, reg.alpha)) is None


def check_an_unevaluable_measure_is_neither_in_band_nor_a_miss() -> None:
    assert mqc.in_band_of(None, (0.0, 1.0)) == mqc.IN_BAND_UNEVALUABLE
    assert mqc.in_band_of(0.5, (0.0, 1.0)) == mqc.IN_BAND_YES
    assert mqc.in_band_of(1.5, (0.0, 1.0)) == mqc.IN_BAND_NO
    row = mqc._band_row("reference hits", None, (0.0, 3.0), "reference only")
    assert row["in_band"] == mqc.IN_BAND_UNEVALUABLE
