# lawcheck: M008 analysis tool -- one pre-registered statistical test end to end: its registration reader, the Q0 gram and window measure, the exact test, the placement anchor and the staged report
"""mine_quote_class -- the PRE-REGISTERED quote test of ruling Q3 (prelude_voices.md revision 4, sec 9).

Does a 4-voice inner voice quote the runner's figure? The registration
`data/mined/nvoice/quotes_4v/preregistration.yaml` was written before any quote measurement on the target
population; this tool READS its `parameters` block and refuses a registration it does not implement, so the
test run is exactly the test registered. Nothing here is tuned after a result: a choice the registration fixes
is a parameter read from it, and a rule it names is asserted to be the rule this code executes.

Order of work (the registration's own order):
  1. the corpus stamp must be the registered one;
  2. PORT CHECK on already-seen data: fig3 with the probe's onset roles must reproduce m5b_quotes_all.py's
     counts exactly, or the run stops before the 4-voice population is read;
  3. THE TEST: cleaned FIG_SOLO alto + tenor lines, R1 roles, Q0 grams, near (lag 0-2 bars) vs far window,
     non-generic grams, one-sided Fisher exact, alpha from the registration; outcome by the registered rule;
  4. the placement anchor, ONLY on PASS;
  5. declared sensitivities and the 3-voice reference (labelled already-seen), none of which decides.

Run:
  .venv\\Scripts\\python.exe tools\\research\\mine_quote_class.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import collections
import datetime
import math
import sqlite3
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import yaml

import nvoice_corpus as nc
from analysis.io.corpus_provenance import stamp_of, to_json
from corpus.tools.canonical.canonical_inputs import text_digest_of

TOPIC = "quotes_4v"
REGISTRATION_FILE = "preregistration.yaml"
RESULT_FILE = "result.yaml"
TOOL = "tools/research/mine_quote_class.py"

BASIS_R1 = "r1"          # VoiceBar.role (ruling R1)
BASIS_ONSET = "onset"    # VoiceBar.onset_role (the probe's roles; port check and sensitivity only)
PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"
REASON_EMPTY_ARM = "empty_arm"
REASON_NO_HITS = "no_hits"
REASON_MIN_P = "min_attainable_p_not_below_alpha"
REASON_PASS = "p_below_alpha_and_near_share_above_far_share"
REASON_FAIL = "fail"
_CLASS_REPEAT, _CLASS_STEP, _CLASS_THIRD, _CLASS_LEAP = 0, 1, 2, 3
_SHARE_DECIMALS = 4
_P_DECIMALS = 6
LINE_NAMES_4 = {0: "soprano", 1: "alto", 2: "tenor", 3: "bass"}
PARALLEL_SHADOW = "parallel_shadow"
DISPLACED_QUOTE = "displaced_quote"
IN_BAND_YES, IN_BAND_NO, IN_BAND_UNEVALUABLE = "yes", "no", "not_evaluable"
# sec 3.3's own count of the free-figuration lone-runner bars, cited beside this tool's movement-bar count because
# the two units differ (the census counts FULL bars). One home for the number and its unit.
CITED_CENSUS_LONE_RUNNER_BARS = 58
CITED_CENSUS_UNIT = "sec 3.3, census definition over full bars"
# The post-run fixes carried into this result (the registration and its sha256 are untouched by all of them).
REVISIONS: tuple[str, ...] = (
    "2026-09-17 post-run fixes (S0 verifier findings, prelude_voices.md sec 10 S0 'Quotes'); the corpus stamp, the "
    "registration, its sha256 and every measured count are unchanged.",
    "negative_result: its window text is now built from the registration's own windows instead of written by hand, "
    "and an INCONCLUSIVE outcome no longer reads as a measured absence -- it reads 'no detectable excess, "
    "underpowered', with the min-attainable p that says why. The registered outcome and consequence are unchanged.",
    "the reference p, which can be unevaluable (an empty arm or no hits gives None), no longer reads as in band: such "
    "a row reads 'not_evaluable' and is listed under unevaluable_predictions. This run's reference p is 0.288189, so "
    "no staged row moved.",
    "the registration's placement_anchor block is now key-checked like every other block (it was read as a bare "
    "key), the registration file is asserted present and non-empty before it is read, and the corpus-stamp gate is a "
    "named function with a reject fixture.",
    "the cited census count (58 lone-runner bars, full-bar unit) is a named constant, not an inline string.",
)

Gram = tuple[tuple[int, float], ...]
GramOccurrences = Mapping[Gram, tuple[float, ...]]   # gram -> absolute start onsets inside the bar

# --- the registration ---------------------------------------------------------------------------------------

# Every rule the registration may name, as THIS code executes it. A registration naming anything else is refused.
IMPLEMENTED: Mapping[tuple[str, str], object] = {
    ("population", "name"): nc.population("fig4_solo_clean").name, ("population", "bars"): "movement_bars",
    ("roles", "basis"): BASIS_R1, ("roles", "companion_role"): nc.ROLE_COMPANION,
    ("roles", "runner_role"): nc.ROLE_RUNNER, ("roles", "runner_lines"): "every_other_line",
    ("gram", "span"): "within_one_bar", ("gram", "pitch"): "highest_per_onset", ("gram", "rhythm_scale"): 1,
    ("gram", "transposition"): "intervals_only", ("generic", "rule"): "four_steps_one_direction",
    ("test", "statistic"): "fisher_exact", ("test", "alternative"): "near_greater", ("test", "grams"): "non_generic",
    ("outcome", "inconclusive"): [REASON_EMPTY_ARM, REASON_NO_HITS, REASON_MIN_P], ("outcome", "pass"): REASON_PASS,
    ("outcome", "otherwise"): REASON_FAIL, ("reference", "population"): nc.population("fig3").name,
    ("reference", "label"): "already_seen", ("port_check", "population"): nc.population("fig3").name,
    ("port_check", "basis"): BASIS_ONSET,
}
PREDICTED_REFERENCE_P = "above alpha"
PREDICTED_TARGET_OUTCOME = "FAIL or INCONCLUSIVE (not PASS)"

_TOP_KEYS = frozenset(("schema", "version", "written_at", "written_before_measurement", "amendments", "git", "ruling",
                       "design_refs", "held_out", "corpus", "parameters", "placement_anchor", "consequence",
                       "predictions", "caveats"))
_ANCHOR_KEYS = frozenset(("runs", "definition", "anchor_is"))
_SECTION_KEYS: Mapping[str, frozenset[str]] = {
    "population": frozenset(("name", "selection", "voices", "members", "excluded", "excluded_why", "tested_ranks",
                             "tested_ranks_are", "bars", "bars_are")),
    "roles": frozenset(("basis", "basis_is", "companion_role", "runner_role", "companion_min_onsets", "runner_lines",
                        "runner_lines_are")),
    "gram": frozenset(("intervals", "span", "pitch", "step_max_semitones", "third_max_semitones", "ioi_decimals",
                       "rhythm_scale", "transposition", "definition")),
    "generic": frozenset(("rule", "definition")),
    "windows": frozenset(("near_lags", "far_first_offset", "far_last_offset", "definition")),
    "test": frozenset(("statistic", "alternative", "grams", "alpha", "definition")),
    "outcome": frozenset(("inconclusive", "pass", "otherwise", "definition")),
    "reference": frozenset(("population", "tested_ranks", "label", "definition")),
    "port_check": frozenset(("population", "basis", "definition", "counts")),
    "sensitivity": frozenset(("free_figuration", "declared")),
}
_CORPUS_KEYS = frozenset(("db", "schema", "db_label", "derivations", "rule"))
_COUNT_KEYS = ("near", "near_non_generic", "far", "far_non_generic")
_CONSEQUENCE_KEYS = frozenset(("fail_or_inconclusive", "pass"))
_PREDICTION_KEYS = frozenset(("basis", "port_check_counts", "reference_3v_middle_r1", "target_4v_inner_pooled"))
_REFERENCE_PREDICTION_KEYS = frozenset(("near_units", "near_non_generic_hits", "far_non_generic_hits", "p_one_sided", "why"))
_TARGET_PREDICTION_KEYS = frozenset(("near_units", "far_units_over_near_units", "near_non_generic_share",
                                     "far_non_generic_share", "outcome", "why"))


@dataclass(frozen=True)
class GramRule:
    intervals: int
    step_max: int
    third_max: int
    ioi_decimals: int


@dataclass(frozen=True)
class Windows:
    near_lags: tuple[int, ...]
    far_first: int
    far_last: int


@dataclass(frozen=True)
class Predictions:
    reference_near_units: tuple[float, float]
    reference_near_non_generic_hits: tuple[float, float]
    reference_far_non_generic_hits: tuple[float, float]
    target_near_units: tuple[float, float]
    target_far_over_near: tuple[float, float]
    target_near_non_generic_share: tuple[float, float]
    target_far_non_generic_share: tuple[float, float]


@dataclass(frozen=True)
class Registration:
    corpus: Mapping[str, object]              # schema, db_label, derivations
    members: tuple[nc.MovementKey, ...]
    tested_ranks: tuple[int, ...]
    min_onsets: int
    gram: GramRule
    windows: Windows
    alpha: float
    reference_ranks: tuple[int, ...]
    port_counts: Mapping[int, Mapping[str, tuple[int, int]]]
    free_figuration: tuple[nc.MovementKey, ...]
    consequence: Mapping[str, str]
    predictions: Predictions
    caveats: Mapping[str, str]
    written_at: str
    anchor_runs: str                          # the registered rule for WHEN the placement anchor runs


def _exact(raw: object, keys: frozenset[str], where: str) -> Mapping[str, Any]:
    assert isinstance(raw, dict), f"{where}: must be a mapping, got {type(raw).__name__}"
    missing, unknown = sorted(keys - set(raw)), sorted(set(raw) - keys)
    assert not missing and not unknown, (
        f"{where}: missing keys {missing}, unknown keys {unknown}. A registration is fixed before measurement; "
        f"this tool reads exactly the registered keys")
    return raw


def _int(raw: object, where: str, low: int = 0) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw >= low, f"{where}: an int >= {low}, got {raw!r}"
    return raw


def _text(raw: object, where: str) -> str:
    assert isinstance(raw, str) and raw.strip(), f"{where}: a non-empty string, got {raw!r}"
    return raw


def _band(raw: object, where: str) -> tuple[float, float]:
    assert isinstance(raw, list) and len(raw) == 2 and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) for x in raw), f"{where}: a band [low, high], got {raw!r}"
    assert raw[0] <= raw[1], f"{where}: band low {raw[0]} above high {raw[1]}"
    return float(raw[0]), float(raw[1])


def _keys(raw: object, where: str) -> tuple[nc.MovementKey, ...]:
    assert isinstance(raw, list) and raw, f"{where}: a non-empty list of [catalog, number, ordinal] triples"
    keys = tuple(nc.key_from_triple(t, source=where) for t in raw)
    assert len(set(keys)) == len(keys), f"{where}: duplicate movement"
    return keys


def _ranks(raw: object, voices: int, where: str) -> tuple[int, ...]:
    assert isinstance(raw, list) and raw, f"{where}: a non-empty list of ranks"
    ranks = tuple(_int(r, where) for r in raw)
    inner = [r for r in ranks if 0 < r < voices - 1]
    assert len(set(ranks)) == len(ranks) and len(inner) == len(ranks), (
        f"{where}: {list(ranks)} must be distinct INNER ranks of a {voices}-voice texture (1..{voices - 2})")
    return ranks


def _implemented(params: Mapping[str, Any]) -> None:
    wrong = {f"{section}.{field}": (params[section][field], want) for (section, field), want in IMPLEMENTED.items()
             if params[section][field] != want}
    assert not wrong, (f"registration names rules this tool does not execute {{field: (registered, implemented)}}: "
                       f"{wrong}. Stop and report; never edit the registration after measurement")


def _gram_rule(raw: Mapping[str, Any]) -> GramRule:
    rule = GramRule(_int(raw["intervals"], "gram.intervals", 1), _int(raw["step_max_semitones"], "gram.step_max", 1),
                    _int(raw["third_max_semitones"], "gram.third_max", 1), _int(raw["ioi_decimals"], "gram.ioi_decimals"))
    assert rule.step_max < rule.third_max, f"gram: step max {rule.step_max} must lie below third max {rule.third_max}"
    return rule


def _windows(raw: Mapping[str, Any]) -> Windows:
    lags = raw["near_lags"]
    assert isinstance(lags, list) and lags, "windows.near_lags: a non-empty list of bar lags"
    near = tuple(_int(x, "windows.near_lags") for x in lags)
    assert len(set(near)) == len(near), f"windows.near_lags: duplicate lag in {near}"
    first, last = _int(raw["far_first_offset"], "windows.far_first_offset"), _int(raw["far_last_offset"], "windows.far_last_offset")
    assert max(near) < first <= last, f"windows: the far window {first}..{last} must lie beyond every near lag {near}"
    return Windows(near, first, last)


def _port_counts(raw: object) -> dict[int, dict[str, tuple[int, int]]]:
    assert isinstance(raw, dict) and raw, "port_check.counts: a mapping rank -> counts"
    out: dict[int, dict[str, tuple[int, int]]] = {}
    for rank, row in raw.items():
        where = f"port_check.counts.{rank}"
        _exact(row, frozenset(_COUNT_KEYS), where)
        pairs = {k: row[k] for k in _COUNT_KEYS}
        assert all(isinstance(p, list) and len(p) == 2 for p in pairs.values()), f"{where}: each count is [hits, units]"
        out[_int(rank, where)] = {k: (_int(p[0], where), _int(p[1], where)) for k, p in pairs.items()}
        assert all(h <= n for h, n in out[rank].values()), f"{where}: hits exceed units in {out[rank]}"
    return out


def _predictions(raw: object) -> Predictions:
    body = _exact(raw, _PREDICTION_KEYS, "predictions")
    ref = _exact(body["reference_3v_middle_r1"], _REFERENCE_PREDICTION_KEYS, "predictions.reference_3v_middle_r1")
    tgt = _exact(body["target_4v_inner_pooled"], _TARGET_PREDICTION_KEYS, "predictions.target_4v_inner_pooled")
    assert ref["p_one_sided"] == PREDICTED_REFERENCE_P, f"predictions: reference p must read {PREDICTED_REFERENCE_P!r}"
    assert tgt["outcome"] == PREDICTED_TARGET_OUTCOME, f"predictions: target outcome must read {PREDICTED_TARGET_OUTCOME!r}"
    w = "predictions"
    return Predictions(_band(ref["near_units"], w), _band(ref["near_non_generic_hits"], w),
                       _band(ref["far_non_generic_hits"], w), _band(tgt["near_units"], w),
                       _band(tgt["far_units_over_near_units"], w), _band(tgt["near_non_generic_share"], w),
                       _band(tgt["far_non_generic_share"], w))


def parse_registration(raw: object) -> Registration:
    """The registration as data. External data: every key, type and implemented rule is checked."""
    top = _exact(raw, _TOP_KEYS, "registration")
    assert top["written_before_measurement"] is True, "registration: written_before_measurement must be true"
    params = _exact(top["parameters"], frozenset(_SECTION_KEYS), "parameters")
    for section, keys in _SECTION_KEYS.items():
        _exact(params[section], keys, f"parameters.{section}")
    _implemented(params)
    pop, corpus = params["population"], _exact(top["corpus"], _CORPUS_KEYS, "corpus")
    voices = _int(pop["voices"], "population.voices", 1)
    members, excluded = _keys(pop["members"], "population.members"), _keys(pop["excluded"], "population.excluded")
    assert voices == nc.population("fig4_solo_clean").voices and members == nc.population("fig4_solo_clean").members, (
        f"population: registered {voices} voices {[k.label for k in members]} is not nvoice_corpus FIG4_SOLO_CLEAN")
    assert excluded == nc.movement_set("contaminated_4v") and not set(members) & set(excluded), "population.excluded: not the contaminated three"
    free = _keys(params["sensitivity"]["free_figuration"], "sensitivity.free_figuration")
    assert set(free) <= set(members), f"sensitivity.free_figuration: {[k.label for k in free]} must be members"
    rule = _gram_rule(params["gram"])
    min_onsets = _int(params["roles"]["companion_min_onsets"], "roles.companion_min_onsets", rule.intervals + 1)
    alpha = params["test"]["alpha"]
    assert isinstance(alpha, float) and 0 < alpha < 1, f"test.alpha: a probability in (0, 1), got {alpha!r}"
    derivations = corpus["derivations"]
    assert isinstance(derivations, list) and derivations, "corpus.derivations: the registered corpus stamp"
    consequence = _exact(top["consequence"], _CONSEQUENCE_KEYS, "consequence")
    assert isinstance(top["caveats"], dict) and top["caveats"], "caveats: a non-empty mapping"
    anchor = _exact(top["placement_anchor"], _ANCHOR_KEYS, "placement_anchor")
    for field in sorted(_ANCHOR_KEYS):
        _text(anchor[field], f"placement_anchor.{field}")
    return Registration(
        corpus={"schema": _text(corpus["schema"], "corpus.schema"), "db_label": _text(corpus["db_label"], "corpus.db_label"),
                "derivations": [_text(d, "corpus.derivations") for d in derivations]},
        members=members, tested_ranks=_ranks(pop["tested_ranks"], voices, "population.tested_ranks"),
        min_onsets=min_onsets, gram=rule, windows=_windows(params["windows"]), alpha=alpha,
        reference_ranks=_ranks(params["reference"]["tested_ranks"], nc.population("fig3").voices, "reference.tested_ranks"),
        port_counts=_port_counts(params["port_check"]["counts"]), free_figuration=free,
        consequence={k: _text(v, f"consequence.{k}") for k, v in consequence.items()},
        predictions=_predictions(top["predictions"]),
        caveats={str(k): _text(v, f"caveats.{k}") for k, v in top["caveats"].items()},
        written_at=_text(top["written_at"], "written_at"), anchor_runs=_text(anchor["runs"], "placement_anchor.runs"))


# --- Q0 grams and windows --------------------------------------------------------------------------------------

def interval_class(semitones: int, rule: GramRule) -> int:
    size = abs(semitones)
    klass = (_CLASS_REPEAT if size == 0 else _CLASS_STEP if size <= rule.step_max
             else _CLASS_THIRD if size <= rule.third_max else _CLASS_LEAP)
    return klass if semitones >= 0 else -klass


def bar_grams(cell: nc.VoiceBar, rule: GramRule) -> GramOccurrences:
    """Every `intervals + 1` consecutive onsets of the bar -> (interval class, exact IOI) gram, with its start onsets."""
    found: dict[Gram, list[float]] = collections.defaultdict(list)
    pitches, onsets = cell.pitches, cell.onsets
    for i in range(len(pitches) - rule.intervals):
        gram = tuple((interval_class(pitches[j + 1] - pitches[j], rule), round(onsets[j + 1] - onsets[j], rule.ioi_decimals))
                     for j in range(i, i + rule.intervals))
        found[gram].append(onsets[i])
    return {g: tuple(starts) for g, starts in found.items()}


def is_generic(gram: Gram) -> bool:
    """four_steps_one_direction: every interval class +1, or every one -1 (m5b generic() as executed)."""
    classes = {klass for klass, _ in gram}
    return classes in ({_CLASS_STEP}, {-_CLASS_STEP})


def is_all_repeat(gram: Gram) -> bool:
    return {klass for klass, _ in gram} == {_CLASS_REPEAT}


def cell_role(cell: nc.VoiceBar, basis: str) -> str:
    assert basis in (BASIS_R1, BASIS_ONSET), f"cell_role: unknown role basis {basis!r}"
    return cell.role if basis == BASIS_R1 else cell.onset_role


def far_window(bar: int, n_bars: int, windows: Windows) -> tuple[int, ...]:
    after = tuple(x for x in range(bar + windows.far_first, bar + windows.far_last + 1) if x < n_bars)
    return after or tuple(x for x in range(bar - windows.far_last, bar - windows.far_first + 1) if x >= 0)


def gram_table(bars: Sequence[Sequence[nc.VoiceBar]], rule: GramRule) -> tuple[tuple[GramOccurrences, ...], ...]:
    return tuple(tuple(bar_grams(cell, rule) for cell in row) for row in bars)


def window_grams(bars: Sequence[Sequence[nc.VoiceBar]], table: Sequence[Sequence[GramOccurrences]],
                 bar_indices: Iterable[int], exclude_rank: int, basis: str) -> set[Gram]:
    """The grams of every runner bar of every OTHER line in the given bars (bars outside the movement skipped)."""
    out: set[Gram] = set()
    for x in bar_indices:
        if not 0 <= x < len(bars):
            continue
        for rank, cell in enumerate(bars[x]):
            out |= set(table[x][rank]) if rank != exclude_rank and cell_role(cell, basis) == nc.ROLE_RUNNER else set()
    return out


@dataclass(frozen=True)
class Unit:
    """One companion bar of one tested line, with its near arm and (when present) far arm results."""
    key: nc.MovementKey
    bar: int
    rank: int
    near_hit: bool
    near_non_generic: bool
    near_repeat_only: bool      # its non-generic near hit rests only on all-repeat grams
    far_present: bool
    far_hit: bool
    far_non_generic: bool
    far_repeat_only: bool


def _meet(own: set[Gram], window: set[Gram]) -> tuple[bool, bool, bool]:
    shared = own & window
    specific = {g for g in shared if not is_generic(g)}
    return bool(shared), bool(specific), bool(specific) and all(is_all_repeat(g) for g in specific)


def piece_units(key: nc.MovementKey, bars: Sequence[Sequence[nc.VoiceBar]], ranks: Sequence[int], basis: str,
                rule: GramRule, windows: Windows, min_onsets: int) -> list[Unit]:
    table = gram_table(bars, rule)
    out: list[Unit] = []
    for b, row in enumerate(bars):
        for rank in ranks:
            cell = row[rank]
            if cell_role(cell, basis) != nc.ROLE_COMPANION or len(cell.pitches) < min_onsets:
                continue
            near = window_grams(bars, table, (b - lag for lag in windows.near_lags), rank, basis)
            if not near:
                continue
            own = set(table[b][rank])
            far = window_grams(bars, table, far_window(b, len(bars), windows), rank, basis)
            near_hit, near_specific, near_repeat = _meet(own, near)
            far_hit, far_specific, far_repeat = _meet(own, far)
            out.append(Unit(key, b, rank, near_hit, near_specific, near_repeat, bool(far), far_hit, far_specific, far_repeat))
    return out


# --- counts and the exact test ---------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tally:
    near_units: int
    near_hits: int
    near_non_generic: int
    far_units: int
    far_hits: int
    far_non_generic: int
    near_repeat_only: int
    far_repeat_only: int
    paired_both: int            # units in both arms with a non-generic hit in both
    paired_near_only: int
    paired_far_only: int
    paired_neither: int


def tally(units: Sequence[Unit]) -> Tally:
    paired = [u for u in units if u.far_present]
    return Tally(
        near_units=len(units), near_hits=sum(u.near_hit for u in units),
        near_non_generic=sum(u.near_non_generic for u in units), far_units=len(paired),
        far_hits=sum(u.far_hit for u in paired), far_non_generic=sum(u.far_non_generic for u in paired),
        near_repeat_only=sum(u.near_repeat_only for u in units), far_repeat_only=sum(u.far_repeat_only for u in paired),
        paired_both=sum(u.near_non_generic and u.far_non_generic for u in paired),
        paired_near_only=sum(u.near_non_generic and not u.far_non_generic for u in paired),
        paired_far_only=sum(u.far_non_generic and not u.near_non_generic for u in paired),
        paired_neither=sum(not u.near_non_generic and not u.far_non_generic for u in paired))


def fisher_greater(a: int, n: int, c: int, m: int) -> float:
    """One-sided Fisher exact p = P(X >= a), X ~ Hypergeometric(n + m, a + c, n), computed exactly."""
    assert all(isinstance(x, int) and x >= 0 for x in (a, n, c, m)) and a <= n and c <= m, (
        f"fisher_greater: counts must be ints with 0 <= hits <= units, got a={a} n={n} c={c} m={m}")
    total, hits = n + m, a + c
    tail = sum(math.comb(hits, x) * math.comb(total - hits, n - x) for x in range(a, min(hits, n) + 1))
    return float(Fraction(tail, math.comb(total, n)))


@dataclass(frozen=True)
class TestOutcome:
    outcome: str
    reason: str
    p: float | None
    p_min_attainable: float | None


def decide(a: int, n: int, c: int, m: int, alpha: float) -> TestOutcome:
    """The registered outcome rule, in its registered order."""
    if n == 0 or m == 0:
        return TestOutcome(INCONCLUSIVE, REASON_EMPTY_ARM, None, None)
    if a + c == 0:
        return TestOutcome(INCONCLUSIVE, REASON_NO_HITS, None, None)
    p = fisher_greater(a, n, c, m)
    extreme = min(a + c, n)
    p_min = fisher_greater(extreme, n, a + c - extreme, m)
    if p_min >= alpha:
        return TestOutcome(INCONCLUSIVE, REASON_MIN_P, p, p_min)
    if p < alpha and a * m > c * n:
        return TestOutcome(PASS, REASON_PASS, p, p_min)
    return TestOutcome(FAIL, REASON_FAIL, p, p_min)


# --- placement anchor (run only on PASS) ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AnchorMatch:
    key: nc.MovementKey
    bar: int
    rank: int
    lag: int
    runner_rank: int
    metric: str          # same_position | displaced
    rank_relation: str   # adjacent | remote
    handover: str        # companion_runs_next_bar | not
    kind: str            # parallel_shadow | displaced_quote


def anchor_match(key: nc.MovementKey, bars: Sequence[Sequence[nc.VoiceBar]], table: Sequence[Sequence[GramOccurrences]],
                 bar_len: float, unit: Unit, basis: str, windows: Windows) -> AnchorMatch:
    """The registered chosen match: smallest lag, rank distance, companion occurrence, gram, then runner rank."""
    b, rank = unit.bar, unit.rank
    own = table[b][rank]
    candidates = [(lag, abs(r - rank), start, g, r)
                  for g in own if not is_generic(g) for lag in windows.near_lags if 0 <= b - lag < len(bars)
                  for r, cell in enumerate(bars[b - lag])
                  if r != rank and cell_role(cell, basis) == nc.ROLE_RUNNER and g in table[b - lag][r]
                  for start in own[g]]
    assert candidates, f"{key.label} bar {b + 1} rank {rank}: anchor asked of a unit with no non-generic near hit"
    lag, distance, start, gram, runner = min(candidates)
    offset = start - b * bar_len
    same = any(abs((s - (b - lag) * bar_len) - offset) < nc.EPS for s in table[b - lag][runner][gram])
    runs_next = b + 1 < len(bars) and cell_role(bars[b + 1][rank], basis) == nc.ROLE_RUNNER
    return AnchorMatch(key, b, rank, lag, runner, "same_position" if same else "displaced",
                       "adjacent" if distance == 1 else "remote", "companion_runs_next_bar" if runs_next else "not",
                       PARALLEL_SHADOW if lag == 0 and same else DISPLACED_QUOTE)


def placement_anchor(pieces: Sequence[nc.NVoicePiece], units: Sequence[Unit], reg: Registration) -> dict[str, object]:
    matches: list[AnchorMatch] = []
    for piece in pieces:
        table = gram_table(piece.bars, reg.gram)
        matches += [anchor_match(piece.key, piece.bars, table, piece.bar_len, u, BASIS_R1, reg.windows)
                    for u in units if u.key == piece.key and u.near_non_generic]
    return {"run": True, **anchor_summary(matches)}


def anchor_summary(matches: Sequence[AnchorMatch]) -> dict[str, object]:
    fields = ("lag", "metric", "rank_relation", "handover", "kind")
    return {"n": len(matches), **{f: dict(sorted(collections.Counter(getattr(m, f) for m in matches).items()))
                                  for f in fields},
            "matches": [{"movement": m.key.as_triple(), "bar": m.bar + 1, "line_rank": m.rank, "lag": m.lag,
                         "runner_rank": m.runner_rank, "metric": m.metric, "kind": m.kind} for m in matches]}


# --- the run --------------------------------------------------------------------------------------------------------

def _share(hits: int, units: int) -> float | None:
    return round(hits / units, _SHARE_DECIMALS) if units else None


def _rounded(p: float | None) -> float | None:
    return None if p is None else round(p, _P_DECIMALS)


def tally_record(t: Tally, alpha: float) -> dict[str, object]:
    verdict = decide(t.near_non_generic, t.near_units, t.far_non_generic, t.far_units, alpha)
    return {"near": {"units": t.near_units, "hits": t.near_hits, "non_generic_hits": t.near_non_generic,
                     "non_generic_share": _share(t.near_non_generic, t.near_units),
                     "non_generic_hits_resting_only_on_all_repeat_grams": t.near_repeat_only},
            "far": {"units": t.far_units, "hits": t.far_hits, "non_generic_hits": t.far_non_generic,
                    "non_generic_share": _share(t.far_non_generic, t.far_units),
                    "non_generic_hits_resting_only_on_all_repeat_grams": t.far_repeat_only},
            "all_grams_p_one_sided": _rounded(fisher_greater(t.near_hits, t.near_units, t.far_hits, t.far_units))
            if t.near_units and t.far_units else None,
            "non_generic_p_one_sided": _rounded(verdict.p), "min_attainable_p": _rounded(verdict.p_min_attainable),
            "registered_rule_would_read": verdict.outcome, "registered_rule_reason": verdict.reason,
            "paired_non_generic": {"both": t.paired_both, "near_only": t.paired_near_only,
                                   "far_only": t.paired_far_only, "neither": t.paired_neither}}


def port_check(units: Sequence[Unit], registered: Mapping[int, Mapping[str, tuple[int, int]]]) -> dict[str, object]:
    rows: dict[int, dict[str, object]] = {}
    same: list[bool] = []
    for rank, want in sorted(registered.items()):
        t = tally([u for u in units if u.rank == rank])
        got = {"near": (t.near_hits, t.near_units), "near_non_generic": (t.near_non_generic, t.near_units),
               "far": (t.far_hits, t.far_units), "far_non_generic": (t.far_non_generic, t.far_units)}
        same.append(got == dict(want))
        rows[rank] = {"measured": {k: list(v) for k, v in got.items()},
                      "registered": {k: list(v) for k, v in want.items()}, "reproduces": same[-1]}
    return {"reproduces": all(same), "per_rank": rows}


def population_units(pieces: Sequence[nc.NVoicePiece], ranks: Sequence[int], basis: str, reg: Registration) -> list[Unit]:
    return [u for p in pieces for u in piece_units(p.key, p.bars, ranks, basis, reg.gram, reg.windows, reg.min_onsets)]


def in_band_of(value: float | None, band: tuple[float, float]) -> str:
    """yes / no / not_evaluable. A measure the run could not compute (None) is NOT in band and is NOT a miss: it is
    unevaluable, and saying 'yes' would read as a confirmed prediction."""
    if value is None:
        return IN_BAND_UNEVALUABLE
    return IN_BAND_YES if band[0] - nc.EPS <= value <= band[1] + nc.EPS else IN_BAND_NO


def _band_row(measure: str, value: float | None, band: tuple[float, float], consequence: str) -> dict[str, object]:
    return {"measure": measure, "value": value, "band": list(band), "in_band": in_band_of(value, band),
            "design_consequence": consequence}


def prediction_rows(reg: Registration, target: Tally, outcome: str, reference: Tally,
                    reference_p: float | None, port_ok: bool) -> list[dict[str, object]]:
    pr = reg.predictions
    ratio = round(target.far_units / target.near_units, _SHARE_DECIMALS) if target.near_units else None
    return [
        {"measure": "port check (fig3, onset roles) reproduces m5b counts", "value": port_ok, "band": "exact",
         "in_band": IN_BAND_YES if port_ok else IN_BAND_NO, "design_consequence": "the code implements Q0 as probed"},
        _band_row("4v inner near units", target.near_units, pr.target_near_units, "sample size of the test"),
        _band_row("4v far units / near units", ratio, pr.target_far_over_near, "far-arm coverage"),
        _band_row("4v near non-generic share", _share(target.near_non_generic, target.near_units),
                  pr.target_near_non_generic_share, "quote rate if a class existed"),
        _band_row("4v far non-generic share", _share(target.far_non_generic, target.far_units),
                  pr.target_far_non_generic_share, "chance rate within the piece"),
        {"measure": "4v outcome", "value": outcome, "band": PREDICTED_TARGET_OUTCOME,
         "in_band": IN_BAND_YES if outcome != PASS else IN_BAND_NO,
         "design_consequence": "decides the quote class (Q3)"},
        _band_row("3v middle (r1) near units", reference.near_units, pr.reference_near_units, "reference only"),
        _band_row("3v middle (r1) near non-generic hits", reference.near_non_generic,
                  pr.reference_near_non_generic_hits, "reference only"),
        _band_row("3v middle (r1) far non-generic hits", reference.far_non_generic,
                  pr.reference_far_non_generic_hits, "reference only"),
        {"measure": "3v middle (r1) one-sided p", "value": _rounded(reference_p), "band": PREDICTED_REFERENCE_P,
         "in_band": IN_BAND_UNEVALUABLE if reference_p is None else
                    (IN_BAND_YES if reference_p >= reg.alpha else IN_BAND_NO),
         "design_consequence": "reference only (already-seen data)"}]


def _per(units: Sequence[Unit], field: str, alpha: float, names: Mapping[Any, str] | None = None) -> dict[str, object]:
    groups: dict[Any, list[Unit]] = collections.defaultdict(list)
    for u in units:
        groups[getattr(u, field)].append(u)
    label = (lambda k: names[k]) if names else (lambda k: k.label)
    return {label(k): tally_record(tally(v), alpha) for k, v in sorted(groups.items())}


def sensitivities(reg: Registration, pieces: Sequence[nc.NVoicePiece], primary: Sequence[Unit]) -> dict[str, object]:
    onset = population_units(pieces, reg.tested_ranks, BASIS_ONSET, reg)
    free = [u for u in primary if u.key in reg.free_figuration]
    lone = sum(p.lone_runner(b) is not None for p in pieces if p.key in reg.free_figuration for b in range(p.n_bars))
    return {"declared": "reported beside the test; none of these decides",
            "onset_role_basis": tally_record(tally(onset), reg.alpha),
            "per_line": _per(primary, "rank", reg.alpha, LINE_NAMES_4),
            "per_piece": _per(primary, "key", reg.alpha),
            "free_figuration": {"members": [k.as_triple() for k in reg.free_figuration],
                                **tally_record(tally(free), reg.alpha),
                                "r1_lone_runner_movement_bars": lone,
                                "cited_census_lone_runner_bars":
                                    f"{CITED_CENSUS_LONE_RUNNER_BARS} ({CITED_CENSUS_UNIT})"}}


def run(conn: sqlite3.Connection, reg: Registration) -> tuple[dict[str, object], bool]:
    """(the result record, whether the test ran). The port check gates the 4-voice population."""
    fig3 = nc.load_population(conn, nc.population("fig3"))
    port = port_check(population_units(fig3, sorted(reg.port_counts), BASIS_ONSET, reg), reg.port_counts)
    record: dict[str, object] = {"port_check": port}
    if not port["reproduces"]:
        record["stopped"] = "the port check did not reproduce the probe; the 4-voice population was not read"
        return record, False
    pieces = nc.load_population(conn, nc.population("fig4_solo_clean"))
    assert tuple(p.key for p in pieces) == reg.members, "loaded population is not the registered membership"
    units = population_units(pieces, reg.tested_ranks, BASIS_R1, reg)
    target = tally(units)
    verdict = decide(target.near_non_generic, target.near_units, target.far_non_generic, target.far_units, reg.alpha)
    anchor = (placement_anchor(pieces, units, reg) if verdict.outcome == PASS
              else {"run": False, "why": f"outcome {verdict.outcome}: registered to run on PASS only",
                    "registered_rule": reg.anchor_runs})
    reference_units = population_units(fig3, reg.reference_ranks, BASIS_R1, reg)
    reference = tally(reference_units)
    reference_p = decide(reference.near_non_generic, reference.near_units, reference.far_non_generic,
                         reference.far_units, reg.alpha).p
    record.update(_test_record(reg, pieces, target, verdict))
    record["placement_anchor"] = anchor
    record["sensitivity"] = sensitivities(reg, pieces, units)
    record["reference_3v"] = {"label": "ALREADY-SEEN DATA: fig3 middle line, the registered statistic; decides nothing",
                              "population": [k.as_triple() for k in nc.population("fig3").members],
                              **tally_record(reference, reg.alpha),
                              "per_piece": _per(reference_units, "key", reg.alpha)}
    rows = prediction_rows(reg, target, verdict.outcome, reference, reference_p, True)
    record["predictions"] = rows
    record["hard_stops"] = [f"{row['measure']}: {row['value']} outside the registered band {row['band']} -- a stop for "
                            f"interpretation, reported and never tuned" for row in rows if row["in_band"] == IN_BAND_NO]
    record["unevaluable_predictions"] = [f"{row['measure']}: the run could not compute it, so the registered band "
                                         f"{row['band']} is neither met nor missed"
                                         for row in rows if row["in_band"] == IN_BAND_UNEVALUABLE]
    return record, True


def _lag_text(lags: Sequence[int]) -> str:
    """A run of lags as 'first-last', a single lag as itself, anything else listed (never a span it is not)."""
    if len(lags) == 1:
        return str(lags[0])
    if list(lags) == list(range(lags[0], lags[-1] + 1)):
        return f"{lags[0]}-{lags[-1]}"
    return str(list(lags))


def window_text(windows: Windows) -> str:
    """The two windows in words, from the registration itself: never written by hand beside it."""
    far = _lag_text(list(range(windows.far_first, windows.far_last + 1)))
    return f"near = lag {_lag_text(sorted(windows.near_lags))} bars, far = {far} bars away"


def negative_result(reg: Registration, target: Tally, verdict: TestOutcome) -> str | None:
    """The negative written into the artefact, claiming exactly what the outcome supports. FAIL is a measured
    absence; INCONCLUSIVE is not -- it is 'no detectable excess, underpowered', because the registered rule stopped
    on a sample no allocation of which could have reached alpha. The registered consequence is unchanged either way."""
    if verdict.outcome == PASS:
        return None
    counts = (f"non-generic near {target.near_non_generic}/{target.near_units}, far "
              f"{target.far_non_generic}/{target.far_units} ({window_text(reg.windows)})")
    tail = ("Arcs and the hold exchange only; quotes only as an S4 A/B, by the pre-chosen branch (Q3 (b)).")
    if verdict.outcome == FAIL:
        return (f"NO QUOTE CLASS: the cleaned 4-voice FIG_SOLO inner lines do not share the runner's Q0 non-generic "
                f"grams near more often than far at alpha {reg.alpha}: {counts}, one-sided p "
                f"{_rounded(verdict.p)}. {tail}")
    power = ("" if verdict.p_min_attainable is None else
             f" The most extreme allocation of the hits observed gives p {_rounded(verdict.p_min_attainable)}, above "
             f"alpha {reg.alpha}, so NO arrangement of this sample could have reached the registered level.")
    return (f"NO DETECTABLE EXCESS, AND THE TEST IS UNDERPOWERED (outcome {verdict.outcome}, {verdict.reason}): "
            f"{counts}.{power} This is NOT evidence that Bach's 4-voice inner lines do not quote the runner -- the "
            f"sample cannot tell. The registered consequence stands unchanged: no quote class is built. {tail}")


def _test_record(reg: Registration, pieces: Sequence[nc.NVoicePiece], target: Tally, verdict: TestOutcome) -> dict[str, object]:
    passed = verdict.outcome == PASS
    return {
        "test": {"population": nc.population("fig4_solo_clean").name, "members": [k.as_triple() for k in reg.members],
                 "lines": [LINE_NAMES_4[r] for r in reg.tested_ranks], "movement_bars": sum(p.n_bars for p in pieces),
                 "alpha": reg.alpha, **tally_record(target, reg.alpha),
                 "outcome": verdict.outcome, "reason": verdict.reason},
        "consequence": reg.consequence["pass"] if passed else reg.consequence["fail_or_inconclusive"],
        "negative_result": negative_result(reg, target, verdict)}


def read_registration(path: Path) -> tuple[Registration, bytes]:
    """(the parsed registration, its exact bytes). External data: the file must be there and hold something --
    a missing or empty registration is a stop, never an improvised default."""
    assert path.is_file(), f"{path}: no registration; the pre-registered test cannot be run without its registration"
    text = path.read_bytes()
    assert text.strip(), f"{path}: the registration is empty"
    return parse_registration(yaml.safe_load(text.decode("utf-8"))), text


def require_registered_corpus(live: Mapping[str, object], reg: Registration) -> None:
    """The live corpus stamp must BE the registered one: another sample is another test, and a run against it is
    not the registered test however close the numbers look."""
    assert live == dict(reg.corpus), (
        f"corpus stamp {dict(live)} is not the registered {dict(reg.corpus)}: a different sample; stop")


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Run the pre-registered 4-voice quote test (ruling Q3) and stage it.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--topic", default=TOPIC, help="data/mined/nvoice/<topic>/ holding preregistration.yaml")
    ns = ap.parse_args(argv)
    out = nc.staged_dir(ns.topic)
    reg, _raw = read_registration(out / REGISTRATION_FILE)
    conn = nc.open_ro(ns.db)
    live = to_json(stamp_of(conn, ns.db))
    require_registered_corpus(live, reg)
    body, ran = run(conn, reg)
    digest = text_digest_of(path=str(out / REGISTRATION_FILE))   # as git stores it: CRLF-proof (A007: the one rule)
    record = {"schema": "nvoice_quote_result", "version": 1, "tool": TOOL,
              "run_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
              "registration": {"file": (Path("data/mined/nvoice") / ns.topic / REGISTRATION_FILE).as_posix(),
                               "sha256": digest, "written_at": reg.written_at},
              "corpus": live, "revisions": list(REVISIONS), **body, "caveats": dict(reg.caveats)}
    (out / RESULT_FILE).write_text(yaml.safe_dump(record, sort_keys=False, width=120), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool=TOOL,
                        populations={nc.population("fig4_solo_clean").name: reg.members, nc.population("fig3").name: nc.population("fig3").members},
                        extra={"registration_sha256": digest, "result": RESULT_FILE, "revisions": list(REVISIONS)})
    test = body.get("test", {})
    print(f"port check reproduces={body['port_check']['reproduces']} test ran={ran} outcome={test.get('outcome')} "
          f"p={test.get('non_generic_p_one_sided')} near={test.get('near')} far={test.get('far')}")
    return 0 if ran else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
