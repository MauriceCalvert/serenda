"""Registered octave combinations for the two complete subject lines of a woven stretto."""
from itertools import product

from weave.weave_complex import WeaveComplex
from weave.weave_line import WeaveLine
from weave.weave_place import SEAT_OCTAVES, realized_midis, seat


def _seats(cx: WeaveComplex, line: WeaveLine, voice: int, level: int) -> list[tuple[int, int, int]]:
    """(preference, octave, head) for each in-band seat under this part's planned apex."""
    lo, hi = cx.bands[voice]
    if cx.apex is not None:
        hi = min(hi, cx.apex[voice])
    fits: list[tuple[int, int]] = []
    for octave in SEAT_OCTAVES:
        pitches = realized_midis(line, cx.key, octave, level)
        if lo <= min(pitches) and max(pitches) <= hi:
            fits.append((octave, pitches[0]))
    if not fits:
        return []
    target: int = seat(cx=cx, line=line, voice=voice, level=level)
    return [(abs(octave - target), octave, head) for octave, head in fits]


def subject_seats(*, cx: WeaveComplex, answer: WeaveLine, lead: int, follower: int,
                  level: int) -> list[tuple[int, int]]:
    """Pairs of octaves in their parts' vertical order, nearest the planned seats first."""
    leader_above = cx.parts.above(lead, follower)
    ranked: list[tuple[int, int, int]] = []
    for (lc, lo, lp), (fc, fo, fp) in product(_seats(cx, cx.lines[0], lead, level),
                                             _seats(cx, answer, follower, level)):
        if lp == fp or (lp > fp) == leader_above:
            ranked.append((lc + fc, lo, fo))
    return [(lo, fo) for _, lo, fo in sorted(ranked)]
