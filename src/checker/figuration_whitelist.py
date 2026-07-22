"""Figuration-machinery whitelist for the plagiarism gate: interval windows
that are generic keyboard figuration, not quotable melody.

Calibrated 2026-07-09 on real bwv1054 output: the surviving unique-source
findings decomposed into mechanical accompaniment classes -- octave-rocking
LH pedals (root-octave alternation in straight notes), paired-note monotone
ascents (scales in doubled notes), and bass octave scale-sweeps whose windows
evaded the plain-scale whitelist only through 1-2 leap intervals at the
window EDGES. All three are the figuration figure itself, shared property of
the idiom; a whitelist entry is never allowed to eat an INTERIOR leap, which
is where quotable melodic identity lives.

Operates on interval sequences only (semitones between consecutive notes);
ratio uniformity is the caller's dimension (checker/interval_ngram.py).
"""

from itertools import accumulate
from typing import Sequence

# Class 1: <= 3 distinct pitches -- octave-rocking pedals, drum alternations,
# pedal hammers. Cardinality is computed on the transposition-invariant
# relative pitch line (cumulative interval sums).
_MAX_DISTINCT_PITCHES: int = 3

# Class 2: monotone stepwise run, repeats allowed (0 does not break
# monotonicity), tolerating up to 2 dropped intervals at the window EDGES
# only (leading + trailing combined) -- never interior.
_MAX_EDGE_DROP: int = 2
_STEP_UP: frozenset[int] = frozenset((0, 1, 2))
_STEP_DOWN: frozenset[int] = frozenset((0, -1, -2))

# Class 3: monotone triad arpeggio -- every interval in one directed set.
_TRIAD_SETS: tuple[frozenset[int], ...] = (
    frozenset((3, 4, 5)), frozenset((-3, -4, -5)))


def is_whitelisted(intervals: Sequence[int]) -> bool:
    """True for generic figuration machinery, never for quotable melody."""
    return (_low_cardinality(intervals=intervals)
            or _monotone_run(intervals=intervals)
            or _triad_arpeggio(intervals=intervals))


def _low_cardinality(intervals: Sequence[int]) -> bool:
    """Class 1: the window's notes use <= 3 distinct pitches."""
    relative: set[int] = set(accumulate(intervals, initial=0))
    return len(relative) <= _MAX_DISTINCT_PITCHES


def _monotone_run(intervals: Sequence[int]) -> bool:
    """Class 2: monotone stepwise with repeats after dropping <= 2 edge
    intervals; an interior leap survives every legal drop and disqualifies."""
    for lead in range(_MAX_EDGE_DROP + 1):
        for trail in range(_MAX_EDGE_DROP + 1 - lead):
            core: frozenset[int] = frozenset(intervals[lead:len(intervals) - trail])
            if core and (core <= _STEP_UP or core <= _STEP_DOWN):
                return True
    return False


def _triad_arpeggio(intervals: Sequence[int]) -> bool:
    """Class 3: monotone triad arpeggio."""
    steps: frozenset[int] = frozenset(intervals)
    return any(steps <= allowed for allowed in _TRIAD_SETS)
