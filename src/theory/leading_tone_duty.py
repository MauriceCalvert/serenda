# Degree convention: 1-based (tonic=1, leading tone=7)

"""The LEADING-NOTE DUTY of one library subject line (subject_quality_first.md addendum A4, 2026-09-29).

A LEADING NOTE is degree 7 in major and, in minor, the degree 7 that `theory.leading_tone` raises -- never the
subtonic of a descending line (a degree 7 left by a falling step sounds natural and owes nothing). Two duties:

- LN-a: a leading note HIGHER than every earlier note is followed, within its next two notes, by a higher note.
  Bob: "shoots straight up to the G-sharp and walks away from it"; Bach leaves 1.4% of his leading notes so.
- LN-b: a leading note entered FROM BELOW is not left by a DOWNWARD leap unless onto the tonic. Bob: "drops the
  leading note to 5"; Bach 3.0-8.8%. Rising broken dominants stay (G B D): Bob's sentences are downward
  abandonments. A leading note approached from above that leaps away is not bound (NOT ADDRESSED, C_3_99).

Both are LISTENER-NAMED BOUNDS (D018/E007), stricter than Bach by design, under the operator's delegation of
his ear to Bob (2026-09-21); the falsifiable half is tests/theory/leading_tone_duty_test.py's must-reject
fixtures.

CARRIED, NEVER REPAIRED. A duty still OPEN at a line's end -- a peak leading note whose two-note window is not
yet complete, or a leading note entered from below that nothing has left yet -- binds the notes that come next:
`duty_broken` judges a line with `closed=False` without condemning what later notes may still pay, and the
next check reads the joined line, so a duty left open at an operation's (or the head's) last note is paid by the next
operation or refused there. `open_duties` names the leading notes still owing. The HEAD is Bach's: a duty wholly
inside it (LN-a's window ends before `bound_from`, LN-b's leaving note lies before it) is his and not judged,
and one left open at the head's last note is carried into the spin (the head-seat decision). The subject's
LAST note is exempt: nothing follows it, so a closed line owes nothing there.
"""
from collections.abc import Sequence

from theory.harmony_scale import parse_key
from theory.leading_tone import LEADING_TONE_DEGREE, RAISED, leading_tone_alterations

_TONIC_DEGREE: int = 1
_MINOR: str = "minor"
_WINDOW: int = 2          # LN-a: the next two notes
_LEAP: int = 2            # a leap is a diatonic third or wider


def leading_notes(*, degrees: Sequence[int], levels: Sequence[int], key: str,
                  natural_minor: bool = False) -> list[bool]:
    """Which notes of the line are leading notes: degree 7 in a major key; in a minor key a degree 7 the
    melodic rule raises (theory.leading_tone), so the subtonic of a descending line is none. A *natural_minor*
    line has no leading note at all: its degree 7 is always the subtonic and owes nothing."""
    if natural_minor and parse_key(key)[1] == _MINOR:
        return [False] * len(degrees)
    if parse_key(key)[1] != _MINOR:
        return [degree == LEADING_TONE_DEGREE for degree in degrees]
    alteration: list[int] = leading_tone_alterations(list(degrees), list(levels), key)
    return [degree == LEADING_TONE_DEGREE and alt == RAISED for degree, alt in zip(degrees, alteration)]


def _abandoned(*, levels: Sequence[int], degrees: Sequence[int], i: int) -> bool:
    """LN-b broken at leading note *i*: entered from below, left by a downward leap not onto the tonic."""
    return (0 < i < len(levels) - 1 and levels[i - 1] < levels[i]
            and levels[i + 1] - levels[i] <= -_LEAP and degrees[i + 1] != _TONIC_DEGREE)


def _peak_window(*, levels: Sequence[int], i: int) -> Sequence[int] | None:
    """The notes that may pay LN-a at a PEAK leading note *i* (higher than every earlier note), or None when
    it stands at no peak and owes no rise."""
    if any(level >= levels[i] for level in levels[:i]):
        return None
    return levels[i + 1:i + 1 + _WINDOW]


def duty_broken(*, levels: Sequence[int], degrees: Sequence[int], key: str, bound_from: int,
                closed: bool, natural_minor: bool = False) -> bool:
    """True when a leading-note duty is BROKEN in the line: LN-b anywhere its leaving note lies at or after
    *bound_from*; LN-a where the window reaching *bound_from* is complete (or the line *closed*) and holds no
    higher note. An open duty at the end of an unclosed line is carried, not broken."""
    assert len(levels) == len(degrees), f"{len(levels)} pitch levels against {len(degrees)} degrees"
    leading: list[bool] = leading_notes(degrees=degrees, levels=levels, key=key, natural_minor=natural_minor)
    for i in range(len(levels) - 1):          # the last note is exempt: nothing follows it
        if not leading[i]:
            continue
        if i + 1 >= bound_from and _abandoned(levels=levels, degrees=degrees, i=i):
            return True
        window: Sequence[int] | None = _peak_window(levels=levels, i=i)
        if (window is not None and i + _WINDOW >= bound_from and (closed or len(window) == _WINDOW)
                and not any(level > levels[i] for level in window)):
            return True
    return False


def open_duties(*, levels: Sequence[int], degrees: Sequence[int], key: str, bound_from: int,
                natural_minor: bool = False) -> tuple[int, ...]:
    """The leading notes whose duty is still OPEN at the line's end, carried into the next notes: a peak with
    an incomplete, unpaid window, or the last note entered from below. In minor a trailing degree 7 owes its
    duty only if the next note does not step down from it (it is then the subtonic)."""
    leading: list[bool] = leading_notes(degrees=degrees, levels=levels, key=key, natural_minor=natural_minor)
    last: int = len(levels) - 1
    owing: list[int] = []
    for i in range(len(levels)):
        window: Sequence[int] | None = _peak_window(levels=levels, i=i)
        rising: bool = (window is not None and len(window) < _WINDOW and i + _WINDOW >= bound_from
                        and not any(level > levels[i] for level in window))
        from_below: bool = i == last and i > 0 and levels[i - 1] < levels[i] and i + 1 >= bound_from
        if leading[i] and (rising or from_below):
            owing.append(i)
    return tuple(owing)
