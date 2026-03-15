"""Subject generator constants and configuration."""
from fractions import Fraction

# ── Duration vocabulary ─────────────────────────────────────────────
DURATION_TICKS: tuple[int, ...] = (1, 2, 3, 4, 6, 8)
DURATION_NAMES: tuple[str, ...] = ('semiquaver', 'quaver', 'dotted quaver', 'crotchet', 'dotted crotchet', 'minim')
NUM_DURATIONS: int = len(DURATION_TICKS)              # derived; keep in sync with DURATION_TICKS

# ── Head (Kopfmotiv) constraints ─────────────────────────────────────
HEAD_LENGTHS: tuple[int, ...] = (3, 4, 5)                  # allowed head note counts; later (3, 4, 5)
HEAD_SIZE: int = max(HEAD_LENGTHS)                    # max head size — used for duration filter
MIN_HEAD_LEAP: int = 4                                # diatonic interval: 3 = a 4th
MIN_HEAD_FINAL_DUR_TICKS: int = 4                     # crotchet — rhythmic articulation at head/tail boundary

# ── Tick / bar geometry ─────────────────────────────────────────────
X2_TICKS_PER_WHOLE: int = 16                          # ticks per semibreve at semiquaver resolution


def _bar_x2_ticks(metre: tuple[int, int]) -> int:
    """X2-ticks per bar for the given metre."""
    return X2_TICKS_PER_WHOLE * metre[0] // metre[1]


# ── Subject length constraints ─────────────────────────────────────
MIN_LAST_DUR_TICKS: int = 4          # final note of subject must be at least a crotchet
MAX_SUBJECT_NOTES: int = 12          # hard ceiling on subject length in notes
MIN_SUBJECT_NOTES: int = 8           # hard floor on subject length in notes

# ── Pitch constraints ───────────────────────────────────────────────
PITCH_LO: int = -7                   # lowest allowed diatonic step from tonic (an octave below)
PITCH_HI: int = 7                    # highest allowed diatonic step from tonic (an octave above)
MAX_LARGE_LEAPS: int = 2             # max leaps of a 5th or larger in the whole subject
MIN_STEP_FRACTION: float = 0.30      # at least half of all intervals must be steps (+-1-2)
RANGE_LO: int = 4                    # minimum melodic range in diatonic steps
RANGE_HI: int = 11                   # maximum melodic range in diatonic steps (an octave + 5th)
MAX_SAME_SIGN_RUN: int = 5           # max consecutive notes moving in the same direction
ALLOWED_FINALS: frozenset[int] = frozenset({0, 4})  # diatonic finals: tonic (0) or dominant (4)
MAX_PITCH_FREQ: int = 2              # no pitch may appear more than twice
MAX_FILL_LEAP: int = 3               # max residual leap (diatonic steps) after stepwise P-slot fill
DEGREES_PER_OCTAVE: int = 7          # diatonic degrees per octave

# ── CP-SAT tail solver parameters ────────────────────────────────────
CPSAT_SOLUTIONS_PER_HEAD: int = 200  # candidate tails to collect per head motif
CPSAT_TAIL_TIMEOUT: float = 2.0      # seconds before CP-SAT solver gives up on one head

# ── Selection parameters ────────────────────────────────────────────
MIN_STRETTO_OFFSETS: int = 1         # minimum number of viable stretto offsets required
MAX_DURS_PER_COUNT: int = 5000       # cap on duration sequences per note-count bucket
MIN_AESTHETIC_SCORE: float = 8.0     # floor: candidates below this are excluded before diversity selection
HEAD_IV_FEATURE_SCALE: float = 2.0   # boost head-interval weight in diversity feature vector
HEAD_IV_FEATURE_WINDOW: int = 3       # number of head/tail intervals in diversity features (independent of HEAD_SIZE)
MIN_DIVERSITY_DISTANCE: float = 1.0   # minimum feature-space distance to accept a new pick

# ── Aesthetic scoring weights (each criterion 0-1, weighted sum) ────
W_RANGE: float = 1.0                 # reward subjects that use a good melodic range
W_DIRECTION_COMMITMENT: float = 1.0  # reward clear directional arcs
W_REPETITION_PENALTY: float = 0.5   # penalise exact pitch-class repetition (reduced SUB-2, pending SUB-3)
W_HARMONIC_VARIETY: float = 1.0     # reward subjects that touch multiple chords
W_FAST_NOTE_DENSITY: float = 1.0    # reward semiquaver presence
W_DURATION_VARIETY: float = 1.0     # reward using multiple distinct note values
W_SCALIC_MONOTONY: float = 2.5      # penalise overwhelmingly stepwise subjects
W_HEAD_CHARACTER: float = 1.5       # reward a characteristic leap in the Kopfmotiv
W_TAIL_MOMENTUM: float = 2.0        # penalise consecutive long notes at subject end
W_DENSITY_TRAJECTORY: float = 3.0   # reward measurable density shift between head and tail (SUB-2)

# ── Music theory constants ──────────────────────────────────────────

CONSONANT_INTERVALS: frozenset[int] = frozenset({0, 3, 4, 5, 7, 8, 9})
CONSONANT_INTERVALS_ABOVE_BASS: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
CROSS_RELATION_PAIRS: frozenset[tuple[int, int]] = frozenset({
    (0, 1), (2, 3), (5, 6), (7, 8), (9, 10),
})
FLAT_KEYS_MAJOR: frozenset[str] = frozenset({"Ab", "Bb", "Cb", "Db", "Eb", "F", "Gb"})
FLAT_KEYS_MINOR: frozenset[str] = frozenset({"Ab", "Bb", "C", "D", "Eb", "F", "G"})
HARMONIC_MINOR_SCALE: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 11)
MAJOR_SCALE: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 10)  # natural minor alias
NATURAL_MINOR_SCALE: tuple[int, ...] = MINOR_SCALE
MODULATION_TARGETS: dict[str, dict[str, tuple[int, str]]] = {
    "major": {
        "I": (0, "major"), "IV": (5, "major"), "V": (7, "major"),
        "ii": (2, "minor"), "iii": (4, "minor"), "vi": (9, "minor"),
    },
    "minor": {
        "I": (0, "minor"), "III": (3, "major"), "IV": (5, "minor"),
        "V": (7, "major"), "VI": (8, "major"), "i": (0, "minor"),
        "ii": (2, "minor"), "iii": (3, "major"), "iv": (5, "minor"),
        "v": (7, "minor"), "vi": (8, "major"),
    },
}
NOTE_NAME_MAP: dict[str, int] = {
    "A": 9, "A#": 10, "Ab": 8,
    "B": 11, "Bb": 10,
    "C": 0, "C#": 1,
    "D": 2, "D#": 3, "Db": 1,
    "E": 4, "Eb": 3,
    "F": 5, "F#": 6,
    "G": 7, "G#": 8, "Gb": 6,
}
NOTE_NAMES_FLAT: tuple[str, ...] = (
    "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B",
)
NOTE_NAMES_SHARP: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)
NOTE_NAMES: tuple[str, ...] = NOTE_NAMES_SHARP
PERFECT_INTERVALS: frozenset[int] = frozenset({0, 7})
STEP_SEMITONES: int = 2
STRETTO_MIN_QUALITY: float = 0.6
STRETTO_OFFSET_COUNT_CEILING: int = 6
STRONG_BEAT_OFFSETS: dict[str, tuple[Fraction, ...]] = {
    "3/4": (Fraction(0),),
    "4/4": (Fraction(0), Fraction(1, 2)),
}
TONIC_TRIAD_DEGREES: tuple[int, ...] = (0, 2, 4)
TRACK_BASS: int = 3
TRACK_SOPRANO: int = 0
TRITONE_SEMITONES: int = 6
VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(2, 1), Fraction(3, 2), Fraction(1, 1), Fraction(3, 4),
    Fraction(1, 2), Fraction(3, 8), Fraction(1, 4), Fraction(3, 16),
    Fraction(1, 8), Fraction(3, 32), Fraction(1, 16), Fraction(1, 32),
})
VALID_DURATIONS_SORTED: tuple[Fraction, ...] = tuple(sorted(VALID_DURATIONS, reverse=True))
VOICE_RANGES: dict[int, tuple[int, int]] = {
    0: (55, 84),
    1: (50, 74),
    2: (45, 69),
    3: (36, 62),
}
_MAX_MUSICAL_DENOM: int = 128
