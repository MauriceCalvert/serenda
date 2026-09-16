"""Static music-theory reference tables for the subject generator.

These are structural invariants -- fixed pitch/interval/harmony tables and
duration sets -- as opposed to the tunable calibration knobs. They are plain
Python literals with no dependency on the sg_tunables.yaml loader, so they live
in their own module and are re-imported by theory.sg_constants (the facade) to
keep every ``from theory.sg_constants import X`` call resolving unchanged.
"""

from fractions import Fraction

MIN_ZONE_BAR_FRACTION: Fraction = Fraction(1, 3)  # every zone >= 1/3 bar

# DEPRECATED by compute_diatonic_bounds (pitch_realization_spec Rule 1).
# Retained as fallback when instrument range is unavailable.
SOLVER_MAX_SPAN_DIATONIC: int = 7

# ---------------------------------------------------------------------------
# Instrument range (MIDI pitch bounds, harpsichord right hand)
# ---------------------------------------------------------------------------

HARPSICHORD_RH_LOW:  int = 53   # F3
HARPSICHORD_RH_HIGH: int = 89   # F6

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

# Declared in common.constants_duration since 2026-07-27 (#0195) -- the planner
# held a second, wider list and the two disagreed silently. Re-exported here so
# every existing ``from theory.sg_constants import VALID_DURATIONS`` resolves
# unchanged. The OWNING SIBLING is imported rather than the common.constants
# facade because this module is deliberately plain literals with no loader
# dependency (see the module docstring), and the facade pulls in siblings that
# read the environment and the data/ tree.
# The GENERATOR vocabulary, re-exported under the name every consumer in this tree already
# imports. It is NOT `common.constants_duration.VALID_DURATIONS` -- that is the wider COMPOSED
# vocabulary (L006, what may reach a Note) and since 2026-08-03 it also holds the demisemiquaver,
# which belongs to the mined figure gestures and to nothing this tree builds. Aliased rather than
# renamed at 13 call sites because the distinction is a property of the TREE, which is how the
# composition and corpus vocabularies are already held apart (D5).
from common.constants_duration import (  # noqa: F401,E402  re-export
    GENERATOR_DURATIONS as VALID_DURATIONS,
)

# ---------------------------------------------------------------------------
# T6 constants
# ---------------------------------------------------------------------------

# The SUBJECT GENERATOR's tick lattice -- its cell geometry and its transform catalogue count in
# 1/SLOTS_PER_WHOLE_NOTE units. It is NOT the legal note-carry
# grid: that is `common.constants_duration.LEGAL_GRID`, which `output.score_source` asserts.
#
# The two were the same number until 2026-08-03 and `score_source` simply borrowed this one,
# which is why reinstating the demisemiquaver looked like it required doubling this lattice.
# It does not, and doubling it would have been a silent change to every subject's rhythm for no
# reason: **a subject never reaches 1/32 anyway** -- `CS_MIN_NOTE_DURATION` below floors subject
# and counter-subject at the QUAVER, eight times coarser. The demisemiquaver is the figure
# vocabulary's, not the subject's (operator ruling 2026-08-03).
SLOTS_PER_WHOLE_NOTE:  int = 16


def off_generator_lattice(durations: frozenset[Fraction]) -> list[Fraction]:
    """The durations that are not a whole multiple of 1/SLOTS_PER_WHOLE_NOTE, ascending."""
    return sorted(d for d in durations if (d * SLOTS_PER_WHOLE_NOTE).denominator != 1)


# Catches the generator vocabulary and this lattice drifting apart: bind VALID_DURATIONS to the
# wider composed set and its demisemiquaver fails here at import, since 1/32 is off a 1/16 lattice.
assert not off_generator_lattice(VALID_DURATIONS), (
    f"every generator duration must land on the 1/{SLOTS_PER_WHOLE_NOTE} lattice; "
    f"{off_generator_lattice(VALID_DURATIONS)} do not -- keep common.constants_duration."
    f"GENERATOR_DURATIONS floored at 1/{SLOTS_PER_WHOLE_NOTE}"
)

CS_MIN_NOTE_DURATION: Fraction = Fraction(1, 8)

# Minimum duration for the final note of subject and CS.
# Prevents abrupt endings on quavers or semiquavers.
MIN_CLOSING_DURATION: Fraction = Fraction(1, 4)
