"""COST -- Bob's GRIND (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.16): an upper note STRUCK with a walk
SEAT (the half-bar line, the chord's root or third) a second, seventh or ninth from it.

Bob, on three rounds of the walked sinfonia C 2 (S8.14.11-12): "the episodes' upper figure grinding in sevenths and
ninths on the beat". The treatment law admits the shape (an appoggiatura or accented passing tone resolves it, R015 the
same), and in Bach it is rare where the bass is struck too: of the upper-part-against-bass pairs on a strong beat of his
episodes, the dissonance struck together with the bass is 1.1% in the WTC four-voice fugues and 0.3% in the sinfonias;
his strong-beat dissonance is HELD into the beat, the suspension (13-15%). Ours before: 25% and 16%
(`tools/fortspinnung/bach_episodes.py` `beat_grind`, the same read on both). A held upper note is not counted: that is
Bach's shape. A cost, one unit a struck pair, never a veto (CLAUDE.md, out of the rut: a listener's fault is a cost).
"""
from collections.abc import Sequence

from common.domain import Note

_GRIND: frozenset[int] = frozenset({1, 2, 10, 11})     # semitones apart, mod 12: a second, a seventh, a ninth


def struck_on_seats(seats: Sequence[Note], uppers: Sequence[Note]) -> int:
    """The upper notes of *uppers* attacked with a walk seat of *seats* and a second, seventh or ninth from it."""
    at: dict[int, list[int]] = {}
    for s in seats:
        at.setdefault(s.onset.ticks, []).append(s.pitch)
    return sum(1 for u in uppers for p in at.get(u.onset.ticks, ())
               if abs(u.pitch - p) % 12 in _GRIND)  # lawcheck: L028 an interval class


def doubled_dissonance(walk: Sequence[Note], uppers: Sequence[Note]) -> int:
    """COST -- Bob's DOUBLED DISSONANCE (toccata_implement.md S4y): the walk notes (any, a seat or a passing note) with
    which two or more upper notes are attacked on ONE pitch class a second, seventh or ninth from it -- a dissonance
    doubled in octaves (three-part Gm/1005 b16: E-flat5 and E-flat4 struck over a walking D3, then B-flat4 and B-flat3
    over A2). A single passing dissonance off the seat stays free (Bach's); doubling one is the fault."""
    at: dict[int, list[int]] = {}
    for u in uppers:
        at.setdefault(u.onset.ticks, []).append(u.pitch)
    count: int = 0
    for w in walk:
        clashing = [p for p in at.get(w.onset.ticks, ()) if abs(p - w.pitch) % 12 in _GRIND]  # lawcheck: L028 an ic
        count += len(clashing) >= 2 and len({p % 12 for p in clashing}) < len(clashing)  # lawcheck: L028 pc
    return count


def under_walk(walk: Sequence[Note], uppers: Sequence[Note]) -> int:
    """COST -- an upper part UNDER the walk (toccata_implement.md S4bb; three-part C/1002 b11): one unit per upper note
    attacked below the walk note sounding at its onset. The checker's `voice_crossing` prices a crossed SPAN once, so a
    whole bar two octaves under the bass cost one, less than an in-band seat's two struck clashes; per note, a brief
    exchange stays cheap and a bar under the bass does not."""
    return sum(1 for u in uppers for w in walk
               if w.onset.ticks <= u.onset.ticks < w.onset.ticks + w.duration.ticks and u.pitch < w.pitch)
