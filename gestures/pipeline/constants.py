"""All tunable constants for the head-gesture miner.

Centralised per the project rule (constants live in one module). Thresholds
are prototype defaults; the operator retunes after the first audition.
"""
from typing import Dict, Tuple

# --- key inference: inferpitch is stored as a sharp-spelled note name ---
# (bach.db uses sharps; flats included defensively in case a baseline DB differs)
PITCH_CLASS_BY_NAME: Dict[str, int] = {
    "C": 0, "B#": 0,
    "C#": 1, "Db": 1,
    "D": 2,
    "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4,
    "F": 5, "E#": 5,
    "F#": 6, "Gb": 6,
    "G": 7,
    "G#": 8, "Ab": 8,
    "A": 9,
    "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11,
}

# --- int -> sharp-spelled note name (the inverse of PITCH_CLASS_BY_NAME) ---
# Matches Key.__str__'s spelling, so tonic provenance reads as the operator
# expects. Used for the habitat tonic label (corpus_io.tonic_name).
TONIC_NAMES: Tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)

# --- the mined corpus: every composer is mined the same way (uniform path). ---
# One distinctiveness pass per composer scores it against the pool of all the
# others, so a single source-of-truth list drives both the audition emit
# (run_mine_heads.py) and the loader-valid pool (tools/build_pool_yaml.py).
# Bach has no privileged genre filter -- comparability is by construction.
COMPOSERS: Tuple[str, ...] = (
    "bach", "corelli", "handel", "pachelbel", "purcell",
    "rameau", "scarlatti", "telemann", "vivaldi",
)

# --- head window: anchored at the subject's first note, a few short lengths ---
# Heads are short; mine 3..5 notes (= 2..4 intervals). DiatonicPattern needs >=2 notes.
HEAD_WINDOW_LENGTHS: Tuple[int, ...] = (3, 4, 5)

# --- distinctiveness (sec.4) ---
# freq is occurrences per 1000 mined windows; alpha smooths the log-odds in those units.
SMOOTHING_ALPHA: float = 1.0

# --- "favourite" gate: a head must recur, across several pieces ---
MIN_BACH_OCCURRENCES: int = 3
MIN_BACH_PIECES: int = 3

# --- quality gate: a head needs melodic motion, not just repeated notes ---
# (mirrors vocabulary.py's max_repeated_proportion; zero-intervals = held pitch)
MAX_REPEATED_PROPORTION: float = 0.5

# --- head rhythm grid: binary + dotted, NO triplets (hard-learned lesson) ---
# Allowing dotted notes already makes quantising hard; allowing triplets makes
# it impossible (they sit on no binary grid, and a mixed grid is ill-posed --
# noisy values snap to the wrong category). So heads live on the 1/32 grid: it
# carries 32nds and dotted (3/16, 3/8, 7/16) but NOT triplets/64ths. We never
# force-quantise a triplet -- a head with one fails the grid test and is
# skipped. 32 divides 96, so values stay exact through signature()'s 96ths.
#
# This is read, not quantise: sheet-music durations are already exact, so
# reading dotted values is safe. The coarse power-of-2 quantise_duration is the
# right tool for HUMAN input (which we exclude), not for reading clean rhythm.
RHYTHM_GRID: int = 32

# A head is mineable iff all its durations are exact on the 1/32 grid. That one
# test means BOTH notated (human performance wouldn't land on 1/32) AND
# triplet-free -- so it is the sheet-vs-human filter and the no-triplet filter
# at once, head-scoped (no full-piece scan needed).

# --- emission ---
TOP_N: int = 40

# --- representation: SIATEC/DiatonicPattern intervals are in tenths of a degree ---
# (1 scale degree == 10; a non-multiple-of-10 interval means an accidental moved)
INTERVAL_TENTHS: int = 10
