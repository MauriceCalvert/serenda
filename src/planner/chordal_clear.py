"""The arioso's readings of the BASS LINE under the upper parts (docs/Tier3_Design/toccata.md S6oo, S6pp): an inner
part's notes clear it by more than a whole step, and the top's step out of a dissonance with it lands on a consonance
with the bass then sounding. Read where the parts are ADMITTED (`ChordalRequest.walkable`, `chordal_heads.options`,
`chordal_suspend._per_part`), not priced: six re-weightings at the search's equilibrium traded these faults for others
(S6ee-S6nn). Split out of `planner.chordal_heads` at the M008 gate.
"""
from __future__ import annotations

from bisect import bisect_left
from fractions import Fraction
from typing import TYPE_CHECKING

from planner.chordal_figure import Notes

if TYPE_CHECKING:
    from planner.chordal_heads import ChordalRequest

_PITCH_CLASSES: int = 12
_CLEAR: int = 2                                 # S6oo: an inner note clears the bass by more than a whole step
_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})  # S6pp: consonant above the bass, as interval classes
_STEP: int = 2                                  # S6pp: a step, the move that resolves


def _arioso(r: ChordalRequest, k: int) -> bool:
    return r.vary_from is not None and r.strikes[k].onset >= r.vary_from


def in_body(r: ChordalRequest, k: int) -> bool:
    """Whether strike *k* lies in an arioso idiom's body, the fast section included (`returns_from`, S6rr: D/1010's fast
    section ran its inner parts under the bass, as the arioso had before S6oo)."""
    return r.returns_from is not None and r.strikes[k].onset >= r.returns_from


def clear(r: ChordalRequest, notes: Notes) -> bool:
    """Whether every note of *notes* lies more than a whole step (`_CLEAR`) above every bass note sounding with it
    (S6oo: Gm/1005 b25's walker ran C3 A2 B-flat2 a second over the bass, Bob's BLOCKER)."""
    if not notes:
        return True
    start: Fraction = min(o for o, _d, _p in notes)
    end: Fraction = max(o + d for o, d, _p in notes)
    bass = r.bass_notes
    last: int = bisect_left(bass, end, key=lambda n: n[0])     # the bass line is in onset order: no note at or after
    first: int = last                                         # *end* overlaps; walk back while a note still sounds
    while first > 0 and bass[first - 1][0] + bass[first - 1][1] > start:
        first -= 1
    under = bass[first:last]
    return all(p > b + _CLEAR for o, d, p in notes for bo, bd, b in under if bo < o + d and o < bo + bd)


def head_clear(r: ChordalRequest, *, k: int, head: int) -> bool:
    """Whether an inner part HOLDING *head* over strike *k* clears the bass line under it, in an arioso idiom's body
    (S6oo: Gm/1005 b25, a held A2 over the bass's passing G2; S6rr); elsewhere always."""
    s = r.strikes[k]
    return not in_body(r, k) or clear(r, [(s.onset, s.duration, head)])


def _bass_at(r: ChordalRequest, t: Fraction) -> int | None:
    """The bass's pitch sounding at *t*, if any -- memoised on the request (the landing fact reads every top line at
    every strike: a capriccio_work profile spent 65 s of 170 scanning the bass line here)."""
    if t not in r.bass_memo:
        r.bass_memo[t] = next((b for bo, bd, b in r.bass_notes if bo <= t < bo + bd), None)
    return r.bass_memo[t]


def resolves_over_bass(r: ChordalRequest, *, k: int, notes: Notes) -> bool:
    """Whether, in the arioso, every step the top's line at strike *k* takes OUT of a dissonance with the bass lands on
    a consonance with the bass then sounding (S6pp: Gm/1005 b25, G5 resolving to F#5 as the bass moved up to G2, a major
    seventh; Bob's BLOCKER, *"four sour chords in a row"*); elsewhere always."""
    if not _arioso(r, k):
        return True
    under = [_bass_at(r, o) for o, _d, _p in notes]
    return all(b is None or c is None or (p - c) % _PITCH_CLASSES in _CONSONANT  # lawcheck: L028 ic above the bass
               or (a - b) % _PITCH_CLASSES in _CONSONANT or abs(p - a) > _STEP  # lawcheck: L028 ic above the bass
               for (_o, _d, a), (_q, _e, p), b, c in zip(notes, notes[1:], under, under[1:]))


def inner_order(r: ChordalRequest, *, k: int, heads: tuple[int, ...], walker: int | None) -> bool:
    """Whether, in an arioso idiom's body, the two inner parts keep their ORDER at strike *k*: the upper's head above
    the lower's, and a walk never crossing the other inner part's head (S6ss: Bob on D/1010, C/1000, Am/1206 and
    Dm/1002, *"tracks 1 and 2 behave like chord-tone pools"*, *"one shared stream of figures, not two lines"*);
    elsewhere always.
    """
    if not in_body(r, k):
        return True
    upper, lower = heads[1], heads[2]
    if upper <= lower:
        return False
    if walker is None:
        return True
    walk = [p for _o, _d, p in r.walk(k=k, head=heads[walker])[0]]
    return all(p > lower for p in walk) if walker == 1 else all(p < upper for p in walk)
