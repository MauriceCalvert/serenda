"""Constants and data tables for the subject generator pipeline.

Structural invariants (zone minima, chord tables, valid durations,
solver limits) are Python literals below. Musical calibration values --
the guesswork numbers -- load from data/rules/sg_tunables.yaml (A001:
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
        f"sg_tunables.yaml not found: {_SG_TUNABLES_PATH} -- the subject "
        f"generator's calibration values are data; restore the file"
    )
    with _SG_TUNABLES_PATH.open(encoding="utf-8") as fh:
        doc: object = yaml.safe_load(fh)
    assert isinstance(doc, dict), f"{_SG_TUNABLES_PATH} must be a mapping"
    return doc


_TUNABLES: dict = _load_tunables()

# #0001: the R014 relaxation hierarchy is data; assert at load time
# that the calibration weights respect it (guards every OD-2 sweep).
# assert_knob_invariants (knob diet 2026-07-21) guards the cross-knob
# soft-limit-below-hard-cap invariants, so a survivor cannot be silently
# switched off by a bad edit.
from theory.relaxation import (  # noqa: E402
    assert_knob_invariants,
    assert_r014_ordering,
)

assert_r014_ordering(tunables=_TUNABLES)
assert_knob_invariants(tunables=_TUNABLES)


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


# ---------------------------------------------------------------------------
# Zone note-count derivation
# ---------------------------------------------------------------------------

KM_MIN_NOTES:         int = 3
# km_max = length_bars + KM_MAX_NOTES_OFFSET; the tunable widens the kopfmotiv
# head-note ceiling (admits longer head gestures) without a code change.
KM_MAX_NOTES_OFFSET:  int = tunable_int("km_max_notes_offset")
KAD_MIN_NOTES:        int = 2
FORT_MIN_NOTES:       int = 3

# ---------------------------------------------------------------------------
# Kopfmotiv span limits
# ---------------------------------------------------------------------------

KOPFMOTIV_SPAN_FUGUE: int = tunable_int("kopfmotiv_span_fugue")
KOPFMOTIV_SPAN_INV:   int = tunable_int("kopfmotiv_span_inv")

CS_MAX_DESCENT_DIATONIC: int = tunable_int("cs_max_descent_diatonic")
SUBJECT_MAX_SPAN_DIATONIC: int = tunable_int("subject_max_span_diatonic")

# ---------------------------------------------------------------------------
# Tonic recurrence
# ---------------------------------------------------------------------------

TONIC_MAX_RECURRENCE: int = tunable_int("tonic_max_recurrence")
KM_TONIC_MAX_COUNT:          int = tunable_int("km_tonic_max_count")
KM_MIN_CHARACTERISTIC_LEAPS: int = tunable_int("km_min_characteristic_leaps")
KM_LEAP_FLOOR_DIATONIC:      int = tunable_int("km_leap_floor_diatonic")

# ---------------------------------------------------------------------------
# Rhythm gate (subject_gate_and_pick.md): a subject is minim/quarter-DOMINATED --
# plodding -- when more than SUBJECT_LONG_NOTE_FRACTION_MAX of its notes are a quarter
# or longer. A "long note" is a quarter (1/4 whole-note) or more; the fraction bound is
# the corpus p90. One sustained OPENING note keeps the fraction low and stays admitted.
# ---------------------------------------------------------------------------

LONG_NOTE_MIN_DURATION: Fraction = Fraction(1, 4)
SUBJECT_LONG_NOTE_FRACTION_MAX: float = tunable_float("subject_long_note_fraction_max")

# ---------------------------------------------------------------------------
# Static music-theory reference tables (see theory.sg_constants_tables).
# Re-imported here so `from theory.sg_constants import X` keeps resolving for
# every table below; the single definition lives in the sibling module.
# ---------------------------------------------------------------------------

from theory.sg_constants_tables import (  # noqa: E402
    CHORD_TONES,
    CONSONANT_INTERVAL_CLASSES,
    CS_MIN_NOTE_DURATION,
    DOMINANT_REGION,
    HARPSICHORD_RH_HIGH,
    HARPSICHORD_RH_LOW,
    MAJOR_PROGRESSIONS,
    MAJOR_SEMITONES,
    MIN_CLOSING_DURATION,
    MIN_ZONE_BAR_FRACTION,
    MINOR_PROGRESSIONS,
    MINOR_SEMITONES,
    SLOTS_PER_WHOLE_NOTE,
    SOLVER_MAX_SPAN_DIATONIC,
    STRONG_BEAT_DISSONANCE_CLASS_WEIGHTS,
    TONIC_REGION,
    VALID_DURATIONS,
)

# ---------------------------------------------------------------------------
# Pair quality thresholds (pair_rules.md)
# ---------------------------------------------------------------------------

# NOTE: the live rhythmic-complementarity gate is COMPLEMENTARITY_MIN_FRACTION
# (0.7, cells_types.py) applied to the fraction of non-coincident attacks; the
# former COMPLEMENTARITY_MIN tunable (0.3) was dead (no consumer) and removed by
# the knob diet 2026-07-21.
PITCH_ADJUSTMENT_MAX_FRACTION: float = 1 / 3

# The crossed-minor-2nd rejection (#0067) is now UNCONDITIONAL (operator ear
# verdict 2026-06-20, hardened from the reject_crossed_minor_second flag by the
# knob diet 2026-07-21): the pair gate always rejects a home-key statement whose
# lower-role voice sounds a semitone ABOVE the subject. The walk lives in
# generate.statement_pair_faults.

# ---------------------------------------------------------------------------
# Transformation safety ranking (index = rank, 0 = safest)
# ---------------------------------------------------------------------------

TRANSFORM_SAFETY_ORDER: tuple[str, ...] = (
    "inverted_redistribution",
    "inverted_same_rhythm",
)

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

PHASE3_SUBJECT_CAP:       int = tunable_int("phase3_subject_cap")
CELL_TABLE_MAX_CELLS:     int = 40
KOPFMOTIV_MIN_POOL:          int   = tunable_int("kopfmotiv_min_pool")
SOLVER_TIME_LIMIT_MS:     int = 800
CS_SOLVER_TIME_LIMIT_MS:  int = 200

# Objective weights (subject continuation, Phase 3)
FIGURE_WEIGHT:            int = tunable_int("figure_weight")
ASCENDING_BONUS:          int = tunable_int("ascending_bonus")
SPAN_BONUS:               int = tunable_int("span_bonus")
LEAP_BONUS:               int = tunable_int("leap_bonus")
SPAN_EXCESS_PENALTY:      int = tunable_int("span_excess_penalty")
SPAN_SOFT_LIMIT:          int = tunable_int("span_soft_limit")
# The stepwise lever (v1_4_plan M2, OD-2): ONE knob for BOTH voices (OD-2
# "one lever, two voices"; the former SUBJECT_STEP_WEIGHT and STEPWISE_BONUS
# were merged 2026-07-21). The subject's effective stepwise reward is
# round(STEPWISE_WEIGHT * affect step_bias), so an affect promising more
# stepwise motion gets proportionally more of it; the CS solve uses it flat
# (see countersubject.py). 0 = the frozen v8 objective.
STEPWISE_WEIGHT:          int = tunable_int("stepwise_weight")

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
# candidate. At 0 the gesture path is not even instantiated -- the
# generator (including its rng stream) is byte-identical v8.
GESTURE_POOL_BIAS:        float = tunable_float("gesture_pool_bias")

# The affect/mode congruence steer (composer_gesture_steering.md 2.3) was
# REMOVED by the knob diet 2026-07-21: its weight defaulted to 0.0 and the
# head-gesture vocabulary carries no mined mode habitat, so it multiplied 0.0
# at any setting. Rebuild it against real mined-habitat data if that pool
# arrives; git holds the reference implementation.

# The kopfmotiv interest gates (no_repeat, tonic cap, characteristic leap
# -- _passes_interest_filters) are memorability heuristics for the
# MACHINE-ENUMERATED pool only; they never judge a curated gesture. A
# gesture is admitted UNCONDITIONALLY (the #0027 affect allow-list was
# removed, composer_gesture_steering.md 2.1) and shaped by GESTURE_POOL_BIAS;
# the only hard constraints on a seed are e/f/g legality and the D013/R015
# statement walk. The Phase S `gesture_gate_waivers` mechanism is retired.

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

# Objective weights (countersubject, Phase 4+). The CS stepwise reward is the
# shared STEPWISE_WEIGHT (one lever, two voices); there is no separate CS knob.
CONTRARY_MOTION_BONUS:    int = tunable_int("contrary_motion_bonus")

# CS rhythm pre-filtering cap
CS_RHYTHM_CANDIDATES_MAX: int = 40

# Early-exit threshold: stop CS rhythm search after this many feasible results
CS_FEASIBLE_EARLY_EXIT:   int = 10

# Maximum orderings kept per duration multiset in fortspinnung enumeration.
# Prevents multisets with many permutations (e.g. {1/2, 1/4, 1/8, 1/8} = 12)
# from drowning out multisets with few (e.g. {1/4, 1/4, 1/4, 1/4} = 1).
MAX_FORT_ORDERINGS: int = 3
MAX_CS_FORT_ORDERINGS: int = 5
