"""Constants and data tables for the subject generator pipeline.

Structural invariants (zone minima, chord tables, valid durations,
solver limits) are Python literals below. Musical calibration values —
the guesswork numbers — load from data/rules/sg_tunables.yaml (A001:
rules are data); the YAML defaults are the frozen v8 behaviour."""

import os
from fractions import Fraction
from pathlib import Path

import yaml

# SERENDA_SG_TUNABLES points a subprocess at an alternate tunables file
# (the leap-diet sweep, v1_4_plan M2). The live tree's default file
# remains the single source of truth for every normal compose.
_SG_TUNABLES_PATH: Path = Path(os.environ.get(
    "SERENDA_SG_TUNABLES",
    str(Path(__file__).resolve().parents[2] / "data" / "rules" / "sg_tunables.yaml"),
))


def _load_tunables() -> dict:
    assert _SG_TUNABLES_PATH.exists(), (
        f"sg_tunables.yaml not found: {_SG_TUNABLES_PATH} — the subject "
        f"generator's calibration values are data; restore the file"
    )
    with _SG_TUNABLES_PATH.open(encoding="utf-8") as fh:
        doc: object = yaml.safe_load(fh)
    assert isinstance(doc, dict), f"{_SG_TUNABLES_PATH} must be a mapping"
    return doc


_TUNABLES: dict = _load_tunables()

# #0001: the R014 relaxation hierarchy is data; assert at load time
# that the calibration weights respect it (guards every OD-2 sweep).
from subject_generator.relaxation import assert_r014_ordering  # noqa: E402

assert_r014_ordering(tunables=_TUNABLES)


def tunable_int(name: str) -> int:
    assert name in _TUNABLES, f"sg_tunables.yaml is missing key {name!r}"
    value: object = _TUNABLES[name]
    assert isinstance(value, int) and not isinstance(value, bool), (
        f"sg_tunables.yaml key {name!r} must be an integer, got {value!r}"
    )
    return value


def tunable_float(name: str) -> float:
    assert name in _TUNABLES, f"sg_tunables.yaml is missing key {name!r}"
    value: object = _TUNABLES[name]
    assert isinstance(value, (int, float)) and not isinstance(value, bool), (
        f"sg_tunables.yaml key {name!r} must be numeric, got {value!r}"
    )
    return float(value)


def tunable_floats(name: str, count: int) -> tuple[float, ...]:
    assert name in _TUNABLES, f"sg_tunables.yaml is missing key {name!r}"
    value: object = _TUNABLES[name]
    assert isinstance(value, list) and len(value) == count, (
        f"sg_tunables.yaml key {name!r} must be a list of {count} numbers, "
        f"got {value!r}"
    )
    assert all(
        isinstance(v, (int, float)) and not isinstance(v, bool) for v in value
    ), f"sg_tunables.yaml key {name!r} must contain only numbers, got {value!r}"
    return tuple(float(v) for v in value)


# ---------------------------------------------------------------------------
# Zone note-count derivation
# ---------------------------------------------------------------------------

KM_MIN_NOTES:         int = 3
# km_max = length_bars + KM_MAX_NOTES_OFFSET; tunable so the kopfmotiv
# head-note ceiling can be widened (admits longer head gestures) without
# a code change (lab: subject generator group).
KM_MAX_NOTES_OFFSET:  int = (
    int(os.environ["SERENDA_KM_MAX_NOTES_OFFSET"])
    if os.environ.get("SERENDA_KM_MAX_NOTES_OFFSET")
    else tunable_int("km_max_notes_offset")
)
KAD_MIN_NOTES:        int = 2
FORT_MIN_NOTES:       int = 3
MIN_ZONE_BAR_FRACTION: Fraction = Fraction(1, 3)  # every zone >= 1/3 bar

# ---------------------------------------------------------------------------
# Kopfmotiv span limits
# ---------------------------------------------------------------------------

KOPFMOTIV_SPAN_FUGUE: int = tunable_int("kopfmotiv_span_fugue")
KOPFMOTIV_SPAN_INV:   int = tunable_int("kopfmotiv_span_inv")

# DEPRECATED by compute_diatonic_bounds (pitch_realization_spec Rule 1).
# Retained as fallback when instrument range is unavailable.
SOLVER_MAX_SPAN_DIATONIC: int = 7
CS_MAX_DESCENT_DIATONIC: int = tunable_int("cs_max_descent_diatonic")
SUBJECT_MAX_SPAN_DIATONIC: int = tunable_int("subject_max_span_diatonic")

# ---------------------------------------------------------------------------
# Instrument range (MIDI pitch bounds per hand assignment)
# ---------------------------------------------------------------------------

HARPSICHORD_RH_LOW:  int = 53   # F3
HARPSICHORD_RH_HIGH: int = 89   # F6
HARPSICHORD_LH_LOW:  int = 36   # C2
HARPSICHORD_LH_HIGH: int = 72   # C5

# ---------------------------------------------------------------------------
# Interval safety classes
# ---------------------------------------------------------------------------

SAFE_STEP_INTERVALS: tuple[int, ...] = (1, 2)
SAFE_LEAP_INTERVALS: tuple[int, ...] = (3, 4)

# ---------------------------------------------------------------------------
# Tonic recurrence
# ---------------------------------------------------------------------------

TONIC_MAX_RECURRENCE: int = tunable_int("tonic_max_recurrence")
KM_TONIC_MAX_COUNT:          int = tunable_int("km_tonic_max_count")
KM_MIN_CHARACTERISTIC_LEAPS: int = tunable_int("km_min_characteristic_leaps")
KM_LEAP_FLOOR_DIATONIC:      int = tunable_int("km_leap_floor_diatonic")

# ---------------------------------------------------------------------------
# Chord tones per Roman numeral (T5, section 20)
# ---------------------------------------------------------------------------

CHORD_TONES: dict[str, frozenset[int]] = {
    # Major
    "I":   frozenset({1, 3, 5}),
    "I6":  frozenset({1, 3, 5}),
    "ii":  frozenset({2, 4, 6}),
    "IV":  frozenset({4, 6, 1}),
    "V":   frozenset({5, 7, 2}),
    "V6":  frozenset({5, 7, 2}),
    "vi":  frozenset({6, 1, 3}),
    # Minor
    "i":   frozenset({1, 3, 5}),
    "dim": frozenset({2, 4, 6}),
    "III": frozenset({3, 5, 7}),
    "iv":  frozenset({4, 6, 1}),
    "v":   frozenset({5, 7, 2}),
    "VI":  frozenset({6, 1, 3}),
    "VII": frozenset({7, 2, 4}),
}

# ---------------------------------------------------------------------------
# Valid chord progressions (Layer 1)
# ---------------------------------------------------------------------------

MAJOR_PROGRESSIONS: dict[str, list[str]] = {
    "I":  ["ii", "IV", "V", "vi"],
    "ii": ["V", "I"],
    "IV": ["V", "I", "ii"],
    "V":  ["I", "vi"],
    "vi": ["ii", "IV", "V"],
}

MINOR_PROGRESSIONS: dict[str, list[str]] = {
    "i":   ["III", "iv", "V", "VI"],
    "III": ["iv", "V", "VI"],
    "iv":  ["V", "i", "VI"],
    "V":   ["i", "VI"],
    "VI":  ["iv", "V"],
}

# ---------------------------------------------------------------------------
# Consonant diatonic intervals (mod 7)
# ---------------------------------------------------------------------------

CONSONANT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 2, 4, 5})

# Relative price of an unprepared strong-beat dissonance by diatonic
# interval class (#0036). Keyed by the dissonant degree-class (the
# classes NOT in CONSONANT_INTERVAL_CLASSES). The seconds/ninths
# (class 1) and sevenths (class 6) are the genuine clangs; the bare
# fourth (class 3) is idiomatic at an entry and carries a smaller
# price. This stratification is the structural shape of the cost; the
# magnitude is the calibration knob strong_beat_dissonance_penalty
# (cs_weights.yaml, default 0). Maps Bob's perceptual reading on
# run-0025 (ic 1/2/10/11 above ic 5) onto degree classes: a second is
# class 1, a seventh/ninth is class 6/1, a fourth is class 3.
STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS: dict[int, int] = {1: 2, 3: 1, 6: 2}

# ---------------------------------------------------------------------------
# Semitone offsets from tonic per diatonic degree
# ---------------------------------------------------------------------------

MAJOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 4, 4: 5, 5: 7, 6: 9, 7: 11}
MINOR_SEMITONES: dict[int, int] = {1: 0, 2: 2, 3: 3, 4: 5, 5: 7, 6: 8, 7: 10}

# ---------------------------------------------------------------------------
# Tonic / dominant regions for answer-type detection
# ---------------------------------------------------------------------------

TONIC_REGION:    frozenset[int] = frozenset({1, 2, 3, 4})
DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})

# ---------------------------------------------------------------------------
# Valid note durations (whole-note units)
# ---------------------------------------------------------------------------

VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(1, 2), Fraction(3, 8), Fraction(1, 4),
    Fraction(3, 16), Fraction(1, 8), Fraction(1, 16),
})

# ---------------------------------------------------------------------------
# T6 constants
# ---------------------------------------------------------------------------

SLOTS_PER_WHOLE_NOTE:  int = 16

# ---------------------------------------------------------------------------
# Pair quality thresholds (pair_rules.md)
# ---------------------------------------------------------------------------

COMPLEMENTARITY_MIN: float = tunable_float("complementarity_min")
PITCH_ADJUSTMENT_MAX_FRACTION: float = 1 / 3

# #0067 (v1.6 M0, wire-but-zeroed): when set, the pair-statement gate also
# rejects a pair whose statement contains a CROSSED minor 2nd (the lower-
# role voice a semitone above the subject — the seed-44 "bar 2.5" clash
# check_piece misses). 0 = frozen behaviour (the clash is admitted); the
# gate's hard kinds stay parallel_perfect / unprepared_dissonance only.
REJECT_CROSSED_MINOR_SECOND: bool = bool(
    tunable_int("reject_crossed_minor_second"),
)

# ---------------------------------------------------------------------------
# Transformation safety ranking (index = rank, 0 = safest)
# ---------------------------------------------------------------------------

TRANSFORM_SAFETY_ORDER: tuple[str, ...] = (
    "inverted_redistribution",
    "inverted_same_rhythm",
)

CS_MIN_NOTE_DURATION: Fraction = Fraction(1, 8)

# Minimum duration for the final note of subject and CS.
# Prevents abrupt endings on quavers or semiquavers.
MIN_CLOSING_DURATION: Fraction = Fraction(1, 4)

# ---------------------------------------------------------------------------
# T7c constants
# ---------------------------------------------------------------------------

CODETTA_SHORT_THRESHOLD: int = 4
CODETTA_MAX_BARS:        int = 2

# ---------------------------------------------------------------------------
# Maximum single-note duration in a subject (prevents degenerate partitions)
# ---------------------------------------------------------------------------
# CP-SAT pipeline constants (T2+)
# ---------------------------------------------------------------------------

KOPFMOTIV_TOP_K:          int = tunable_int("kopfmotiv_top_k")
PHASE3_SUBJECT_CAP:       int = tunable_int("phase3_subject_cap")
CELL_TABLE_MAX_CELLS:     int = 40
KOPFMOTIV_QUALITY_THRESHOLD: float = tunable_float("kopfmotiv_quality_threshold")
KOPFMOTIV_MIN_POOL:          int   = tunable_int("kopfmotiv_min_pool")
SEED_COUNT:               int = 1
SOLVER_TIME_LIMIT_MS:     int = 800
CS_SOLVER_TIME_LIMIT_MS:  int = 200
KOPFMOTIV_EXHAUST_LIMIT:  int = 100_000

# Objective weights (subject continuation, Phase 3)
FIGURE_WEIGHT:            int = tunable_int("figure_weight")
ASCENDING_BONUS:          int = tunable_int("ascending_bonus")
SPAN_BONUS:               int = tunable_int("span_bonus")
LEAP_BONUS:               int = tunable_int("leap_bonus")
SPAN_EXCESS_PENALTY:      int = tunable_int("span_excess_penalty")
SPAN_SOFT_LIMIT:          int = tunable_int("span_soft_limit")
# The leap-diet lever (v1_4_plan M2, OD-2): the subject's effective
# stepwise_bonus is round(SUBJECT_STEP_WEIGHT * affect step_bias), so
# an affect promising more stepwise motion gets proportionally more of
# it. 0 = the frozen v8 objective.
SUBJECT_STEP_WEIGHT:      int = tunable_int("subject_step_weight")

# #0027 Move 4: line span as a relaxable texture cost (R014). The solve
# prefers a line within LINE_SPAN_SOFT_TARGET; LINE_SPAN_EXCESS_PENALTY
# prices each diatonic step beyond it; the hard pair reject is demoted to
# LINE_SPAN_SAFETY_CEILING (well above the soft target). PROVISIONAL --
# the weight awaits operator calibration against the R014 hierarchy.
LINE_SPAN_SOFT_TARGET:     int = tunable_int("line_span_soft_target")
LINE_SPAN_EXCESS_PENALTY:  int = tunable_int("line_span_excess_penalty")
LINE_SPAN_SAFETY_CEILING:  int = tunable_int("line_span_safety_ceiling")

# Phase S S1 (v1_5 OD-A route c, wire-but-zeroed): score bonus added
# to gesture-born kopfmotiv candidates. Kopfmotiv scores live in
# [0, 1], so 1.0 puts every surviving gesture above every v8
# candidate. At 0 the gesture path is not even instantiated — the
# generator (including its rng stream) is byte-identical v8.
GESTURE_POOL_BIAS:        float = (
    float(os.environ["SERENDA_GESTURE_POOL_BIAS"])
    if os.environ.get("SERENDA_GESTURE_POOL_BIAS")
    else tunable_float("gesture_pool_bias")
)

# Affect/mode congruence steer (composer_gesture_steering.md 2.3). A soft
# score bonus = congruence([0,1]) * this weight, added to a gesture seed's
# kopfmotiv score, where congruence is the match between the piece's resolved
# mode and the gesture's mined mode habitat. Wire-but-zeroed: at the default
# 0.0 it adds exactly 0.0, so the generator is byte-identical regardless of
# gesture_pool_bias; it re-ranks, never gates (steer-not-dictate, L003). The
# weight is a taste knob, audition-set.
GESTURE_MODE_CONGRUENCE_WEIGHT: float = (
    float(os.environ["SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT"])
    if os.environ.get("SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT")
    else tunable_float("gesture_mode_congruence_weight")
)

# The kopfmotiv interest gates (no_repeat, tonic cap, characteristic leap
# -- _passes_interest_filters) are memorability heuristics for the
# MACHINE-ENUMERATED pool only; they never judge a curated gesture. A
# gesture is admitted UNCONDITIONALLY (the #0027 affect allow-list was
# removed, composer_gesture_steering.md 2.1) and shaped by GESTURE_POOL_BIAS
# (+ the affect/mode congruence steer); the only hard constraints on a seed
# are e/f/g legality and the D013/R015 statement walk. The Phase S
# `gesture_gate_waivers` mechanism is retired.

# Structural guard, not calibration: cartesian interval resolution per
# gesture is capped here (current data peaks at 8 instantiations).
KM_GESTURE_MAX_INSTANTIATIONS: int = 16

# Archetype steer (#0101). When the brief EXPLICITLY pins `archetype`, the
# kopfmotiv SELECTION is biased toward heads of that family. The bias rides the
# POSITIONAL channel (the shuffle erases score for selection), so a matched
# head is pulled forward in the shuffled pool by its match ratio in [0,1] scaled
# by this weight. Large enough that a fully-matching head leads the pool ahead of
# an unmatched one; the within-family relative shuffle order is preserved. Fires
# only on a pin, so the unpinned corpus is byte-identical (A005).
KM_ARCHETYPE_STEER_WEIGHT: float = 1000.0

# Diatonic interval magnitudes that classify a candidate's family profile
# (#0101). A step is a second, a third is a skip, a leap is >= a fourth (the
# v8 enumerator's KM_LEAP_FLOOR_DIATONIC). These are the family fingerprints the
# positional steer matches enumerated candidates against.
KM_ARCHETYPE_STEP_INTERVAL:  int = 1  # |diatonic interval| of a scalar step
KM_ARCHETYPE_THIRD_INTERVAL: int = 2  # |diatonic interval| of a triadic third

# Sequence head constructor (#0101). A pinned `sequence` archetype builds the
# kopfmotiv as a short cell restated at a fixed diatonic transposition, so the
# head literally "repeats at a different pitch". The cell spans this many notes
# (the repeat doubles it). The internal cell interval and the restatement
# (transposition) interval are each drawn from these signed diatonic
# vocabularies; the constructor enumerates every (internal, transposition) pair
# with internal != transposition (the asymmetry that makes the repeat audible,
# D006) and lets the e/f/g legality gates keep the heads that land chord tones
# on strong beats. Ordered so the construction is deterministic.
KM_SEQUENCE_CELL_NOTES:        int = 2   # notes in the cell before the restatement
KM_SEQUENCE_CELL_INTERVALS:    tuple[int, ...] = (-1, 1, -2, 2)  # within the cell
KM_SEQUENCE_TRANSPOSE_INTERVALS: tuple[int, ...] = (2, -2, 1, -1)  # of the restatement
# A sequence whose cell and transposition are BOTH plain steps (a stepwise
# neighbour figure) is only weakly a "sequence" -- it reads as a scale that
# happens to restate. Its match coverage is scaled by this floor factor so a
# leapier constructed sequence outranks it, keeping the pinned-sequence head
# distinct from the pinned-scalar head. In (0, 1).
KM_SEQUENCE_STEPWISE_FACTOR:   float = 0.5

# Objective weights (countersubject, Phase 4+)
CONTRARY_MOTION_BONUS:    int = tunable_int("contrary_motion_bonus")
STEPWISE_BONUS:           int = tunable_int("stepwise_bonus")

# CS rhythm pre-filtering cap
CS_RHYTHM_CANDIDATES_MAX: int = 40

# Early-exit threshold: stop CS rhythm search after this many feasible results
CS_FEASIBLE_EARLY_EXIT:   int = 10

# Maximum orderings kept per duration multiset in fortspinnung enumeration.
# Prevents multisets with many permutations (e.g. {1/2, 1/4, 1/8, 1/8} = 12)
# from drowning out multisets with few (e.g. {1/4, 1/4, 1/4, 1/4} = 1).
MAX_FORT_ORDERINGS: int = 3
MAX_CS_FORT_ORDERINGS: int = 5
