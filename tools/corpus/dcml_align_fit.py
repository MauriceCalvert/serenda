"""Where one DCML score measure's notes sound on our axis: the matching primitives of `dcml_align`.

Times here are integer GRID units (`KEY_GRID` per whole note) so the vote and the lookups are exact
integer work. A measure is proposed a start by its own notes -- each (score onset, our onset of the
same pitch) pair votes for `our - score` -- and a proposal FITS when at least `MEASURE_FLOOR` of
the measure's onsets sound there within `TOLERANCE`, the slack our humanised MIDI needs (BWV 812
Sarabande sits 1/96 of a whole note off the grid).
"""
from __future__ import annotations

import bisect
from collections import Counter
from fractions import Fraction

from dcml_movement_read import DcmlEvent, DcmlMovement

KEY_GRID = 192                  # per whole note: 1/64 notes and every triplet grid down to 1/48
TOLERANCE = 3                   # grid units (1/64 whole note) an onset may sit off the score's
MEASURE_FLOOR = 0.6             # least share of a measure's onsets that must sound where it is placed

ByPitch = dict[int, list[int]]  # pitch -> our onsets in grid units, ascending


def key(t: Fraction) -> int:
    return round(t * KEY_GRID)


def index(dcml: DcmlMovement, ours: tuple[tuple[Fraction, int], ...]
          ) -> tuple[ByPitch, dict[int, list[DcmlEvent]]]:
    """Our onsets by pitch and the score's notes by measure."""
    by_pitch: ByPitch = {}
    for t, p in sorted(ours):
        by_pitch.setdefault(p, []).append(key(t))
    notes: dict[int, list[DcmlEvent]] = {}
    for n in dcml.notes:
        notes.setdefault(n.mc, []).append(n)
    return by_pitch, notes


def fitting_starts(notes: list[DcmlEvent], by_pitch: ByPitch,
                   bounds: tuple[int | None, int | None], candidates: int) -> list[tuple[int, int]]:
    """(start, onsets found) for the `candidates` best-voted starts inside `bounds` (None = open)
    where the measure fits."""
    votes: Counter[int] = Counter()
    for n in notes:
        times = by_pitch.get(n.midi, [])
        lo = 0 if bounds[0] is None else bisect.bisect_left(times, bounds[0] + key(n.onset))
        hi = len(times) if bounds[1] is None else bisect.bisect_right(times, bounds[1] + key(n.onset))
        votes.update(t - key(n.onset) for t in times[lo:hi])
    found = [(start, sum(_sounds(by_pitch, start + key(n.onset), n.midi) for n in notes))
             for start, _v in votes.most_common(candidates)]
    return [(start, hits) for start, hits in found if hits >= MEASURE_FLOOR * len(notes)]


def _sounds(by_pitch: ByPitch, at: int, pitch: int) -> bool:
    times = by_pitch.get(pitch, [])
    i = bisect.bisect_left(times, at - TOLERANCE)
    return i < len(times) and times[i] <= at + TOLERANCE
