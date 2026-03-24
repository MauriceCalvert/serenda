"""Constants and data tables for the subject generator pipeline."""

from fractions import Fraction


# ---------------------------------------------------------------------------
# Retry / relaxation limits (T4)
# ---------------------------------------------------------------------------

MAX_LAYER2_RETRIES:   int = 200
MAX_RELAXATION_STEPS: int = 3

# ---------------------------------------------------------------------------
# Zone note-count derivation
# ---------------------------------------------------------------------------

KM_MIN_NOTES:         int = 3
KM_MAX_NOTES_OFFSET:  int = 2   # km_max = length_bars + KM_MAX_NOTES_OFFSET
KAD_MIN_NOTES:        int = 2
FORT_MIN_NOTES:       int = 2
MIN_ZONE_BAR_FRACTION: Fraction = Fraction(1, 3)  # every zone >= 1/3 bar

# ---------------------------------------------------------------------------
# Kopfmotiv span limits
# ---------------------------------------------------------------------------

KOPFMOTIV_SPAN_FUGUE: int = 5
KOPFMOTIV_SPAN_INV:   int = 9

# DEPRECATED by compute_diatonic_bounds (pitch_realization_spec Rule 1).
# Retained as fallback when instrument range is unavailable.
SOLVER_MAX_SPAN_DIATONIC: int = 7
CS_MAX_DESCENT_DIATONIC: int = 3
SUBJECT_MAX_SPAN_DIATONIC: int = 14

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

TONIC_MAX_RECURRENCE: int = 2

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
    Fraction(1, 8), Fraction(1, 16),
})

# ---------------------------------------------------------------------------
# T6 constants
# ---------------------------------------------------------------------------

SLOTS_PER_WHOLE_NOTE:  int = 16
CHECKER_OCTAVE:        int = 4
KOPFMOTIV_BASE_UNIT:   Fraction = Fraction(1, 8)
HARMONIC_RHYTHM_ORDER: tuple[str, ...] = ("beat", "half_bar", "bar")

# ---------------------------------------------------------------------------
# T7a constants
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Pair quality thresholds (pair_rules.md)
# ---------------------------------------------------------------------------

COMPLEMENTARITY_MIN: float = 0.3
COMPLEMENTARITY_PREFERRED: float = 0.5
STEP_PREFERENCE_MIN: float = 0.6
FRAGMENT_YIELD_MIN: int = 10
SEQUENCEABLE_LEVELS_MIN: int = 3
SEQUENCEABLE_LEVELS_PREFERRED: int = 4
PITCH_ADJUSTMENT_MAX_FRACTION: float = 1 / 3

# ---------------------------------------------------------------------------
# Suspension chain weights
# ---------------------------------------------------------------------------

SUSPENSION_CHAIN_BONUS: int = 40
SUSPENSION_INDIVIDUAL_BONUS: int = 20
HARMONIC_DIRECTION_BONUS: int = 25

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

SUBJECT_MAX_DURATION: Fraction = Fraction(1, 2)

# ---------------------------------------------------------------------------
# CP-SAT pipeline constants (T2+)
# ---------------------------------------------------------------------------

KOPFMOTIV_TOP_K:          int = 5
PHASE3_SUBJECT_CAP:       int = 30
CELL_TABLE_MAX_CELLS:     int = 40
KOPFMOTIV_QUALITY_THRESHOLD: float = 0.90
SEED_COUNT:               int = 1
SOLVER_TIME_LIMIT_MS:     int = 2000
CS_SOLVER_TIME_LIMIT_MS:  int = 200
KOPFMOTIV_EXHAUST_LIMIT:  int = 100_000

# Objective weights (subject continuation, Phase 3)
FIGURE_WEIGHT:            int = 100
OSCILLATION_PENALTY:      int = 50
ASCENDING_BONUS:          int = 10
SPAN_BONUS:               int = 30
LEAP_BONUS:               int = 20
SPAN_EXCESS_PENALTY:      int = 40
SPAN_SOFT_LIMIT:          int = 10

# Objective weights (countersubject, Phase 4+)
CONTRARY_MOTION_BONUS:    int = 30
OBLIQUE_MOTION_BONUS:     int = 20
STEPWISE_BONUS:           int = 25

# CS rhythm pre-filtering cap
CS_RHYTHM_CANDIDATES_MAX: int = 40

# Early-exit threshold: stop CS rhythm search after this many feasible results
CS_FEASIBLE_EARLY_EXIT:   int = 5

# Maximum orderings kept per duration multiset in fortspinnung enumeration.
# Prevents multisets with many permutations (e.g. {1/2, 1/4, 1/8, 1/8} = 12)
# from drowning out multisets with few (e.g. {1/4, 1/4, 1/4, 1/4} = 1).
MAX_FORT_ORDERINGS: int = 3
MAX_CS_FORT_ORDERINGS: int = 5
