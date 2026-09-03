# Duration convention: whole-note units.

"""Rhythmic BREATHING for the canon engine (design section 11.5).

A strict canon's two voices lock step wherever the dux runs an unbroken fast passage: offset by a
whole-bar delay, both voices attack on the same fast grid, so every dissonance is an exposed fresh
dyad instead of a passing tone against a held note. Measured (canonical.db): Bach's non-octave
canons breathe -- their fast (<= a 16th) notes come in short runs of 2-4 before a longer note, they
are 8th-note based (the third is 34% 16ths, the fifth 2%), and the two voices attack apart 75-79% of
the time, leaving 19-27% dissonant. The unbroken-16th engine surface is 50-53% staggered and 38-45%
dissonant -- roughly double Bach's rate.

These pure helpers measure a line's fast runs so the draw and the walk can cap them (a longer note
must break every run of more than the cap): one voice then holds while the other passes, and the
transient dissonances become passing tones. The `fast` threshold is a 16th (`CANON_FAST_NOTE`); a
note faster than that (a 32nd) is `sub-fast`, which the non-octave canon drops entirely (Bach's
non-octave canons are 8th/16th, not 32nd, music).
"""

from collections.abc import Sequence
from fractions import Fraction

from common.constants import CANON_FAST_NOTE


def _is_fast(dur: Fraction) -> bool:
    return dur <= CANON_FAST_NOTE


def leading_fast(durations: Sequence[Fraction]) -> int:
    """The count of consecutive fast notes from the START (0 if it opens on a longer note)."""
    n = 0
    for d in durations:
        if not _is_fast(d):
            break
        n += 1
    return n


def trailing_fast(durations: Sequence[Fraction]) -> int:
    """The count of consecutive fast notes at the END (0 if it closes on a longer note)."""
    n = 0
    for d in reversed(durations):
        if not _is_fast(d):
            break
        n += 1
    return n


def max_fast_run(durations: Sequence[Fraction]) -> int:
    """The longest run of consecutive fast notes anywhere in the line."""
    best = cur = 0
    for d in durations:
        cur = cur + 1 if _is_fast(d) else 0
        best = max(best, cur)
    return best


def has_sub_fast(durations: Sequence[Fraction]) -> bool:
    """True iff any note is faster than the fast unit (a 32nd or quicker) -- dropped by the
    non-octave canon (Bach's non-octave canons are 8th/16th music)."""
    return any(d < CANON_FAST_NOTE for d in durations)
