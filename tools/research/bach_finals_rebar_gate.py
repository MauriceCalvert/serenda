"""The re-barred close's CADENCE gate (his ruling (a1), 2026-10-02; the finals-widen critique's first MAJOR).

A native closing window is the last two bars of a movement whose final cadence the corpus marked, so the cadence is
in it by construction. A RE-BARRED cut (`bach_finals_window.rebarred_windows`) is a shorter or longer slice ending
on the same barline. Shorter, it can lose the dominant: a 3/8 cut of a 12/8 close is often the tonic flourish alone.
Longer or shorter, it moves the arrival to another beat of the target bar: the source's last bar always lands at the
end of the target's. So a cut is admitted only where it still closes the way Bach closes IN THE TARGET METRE:

- its bass ARRIVES on the tonic at a position in the last bar where native closes of that metre arrive, read from the
  native vocabulary and kept when at least ARRIVAL_MIN_MOVEMENTS movements use it. One movement's position is that
  movement's, not the metre's. Measured on the committed natives: 3/8 arrives on 0 or 1/4, 6/8 on 0 or 3/8, 12/8 on
  0, 3/4 or 9/8;
- its bass sounds the DOMINANT before that arrival, the V of the V-I the source cadence was.

The bass is each attack's lowest sounding pitch (the entry's VERTICALS). The arrival is where the bass reaches the
tonic and stays on it, by pitch class, to the end.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Iterable, Mapping

from bach_finals_features import FINALS_GRID

# A native arrival position is the METRE's once this many movements use it (see the module docstring).
ARRIVAL_MIN_MOVEMENTS: int = 2
_DOMINANT: int = 7        # semitones from the tonic to the dominant


def _basses(gesture: Mapping) -> list[tuple[Fraction, int]]:
    """(onset, lowest sounding pitch class over the tonic) per attack that sounds anything."""
    tonic: int = int(gesture["tonic_pc"])
    return [(Fraction(onset).limit_denominator(FINALS_GRID), (min(midis) - tonic) % 12)  # lawcheck: L028 pitch-class wrap
            for onset, _span, midis in gesture["verticals"] if midis]


def _arrival_index(basses: list[tuple[Fraction, int]]) -> int | None:
    """The index of the attack where the bass reaches the tonic and stays on it, or None (it never ends there)."""
    i: int = len(basses)
    while i > 0 and basses[i - 1][1] == 0:
        i -= 1
    return None if i == len(basses) else i


def bass_arrival(gesture: Mapping) -> Fraction | None:
    """Where in the LAST bar (whole notes from its barline; negative when it arrives earlier) the bass arrives."""
    basses = _basses(gesture)
    i = _arrival_index(basses)
    if i is None:
        return None
    num, den = gesture["metre"]
    return basses[i][0] - (int(gesture["bars"]) - 1) * Fraction(int(num), int(den))


def dominant_before_arrival(gesture: Mapping) -> bool:
    """Whether the bass sounds the dominant at some attack before its arrival."""
    basses = _basses(gesture)
    i = _arrival_index(basses)
    return i is not None and any(pc == _DOMINANT for _o, pc in basses[:i])


def native_arrivals(natives: Iterable[Mapping]) -> dict[tuple[int, int], frozenset[Fraction]]:
    """Per metre, the arrival positions at least ARRIVAL_MIN_MOVEMENTS native closes use."""
    counts: dict[tuple[int, int], Counter] = {}
    for entry in natives:
        assert "rebarred_from" not in entry, (
            f"BWV {entry.get('bwv')}: a re-barred entry is in the native vocabulary -- the arrival positions must be "
            f"read from Bach's own closes only; re-mine data/cadences/bach_finals.json with tools/research/extract_bach_finals.py")
        at = bass_arrival(entry)
        if at is not None:
            counts.setdefault((int(entry["metre"][0]), int(entry["metre"][1])), Counter())[at] += 1
    return {metre: frozenset(p for p, n in c.items() if n >= ARRIVAL_MIN_MOVEMENTS) for metre, c in counts.items()}


def closes_as_bach_does(gesture: Mapping, arrivals: Mapping[tuple[int, int], frozenset[Fraction]]) -> bool:
    """Whether a re-barred cut arrives where the target metre's native closes arrive, after a dominant bass."""
    metre = (int(gesture["metre"][0]), int(gesture["metre"][1]))
    assert metre in arrivals, (
        f"no native close in {metre[0]}/{metre[1]} arrives anywhere: a re-barred cut into it has no Bach arrival to "
        f"match -- the native vocabulary lacks the metre the family names")
    return bass_arrival(gesture) in arrivals[metre] and dominant_before_arrival(gesture)
