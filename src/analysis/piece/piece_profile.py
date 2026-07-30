"""Surface profile for the single-piece digest: grid, continuity, compass, hygiene.

The continuity measure is the one that distinguishes a perpetual-motion surface from
a phrased one: derive the onset lattice from the piece itself (the modal spacing
between consecutive distinct onsets), then report how many lattice slots carry an
onset in ANY voice. A moto-perpetuo scores ~1.0; a piece that breathes does not.
Deriving the grid from the data keeps this metre- and currency-agnostic.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from analysis.io.corpus_reader import Row, dur_name

_RARE = 2          # a duration appearing at most this often is an outlier worth naming
_ISOLATED = 4      # an onset this many grid units clear of the previous one is stranded


@dataclass(frozen=True)
class Surface:
    grid: float          # whole notes per lattice slot (the derived unit)
    slots: int           # lattice slots spanned, first onset to last
    filled: int          # slots carrying an onset in any voice
    occupancy: float     # filled / slots -- 1.0 == unbroken
    longest_gap: int     # the widest run of empty slots, in grid units
    gap_at: float        # the offset the longest gap opens at


def grid_unit(rows: list[Row]) -> float:
    """The piece's own onset lattice: the modal positive gap between consecutive
    distinct onsets. Robust across metres and note currencies, and independent of
    `Duration` (which is IOI-derived on the canonical corpus and quantised on the
    legacy one, so it is the weaker signal)."""
    onsets = sorted({round(r.offset, 6) for r in rows})
    assert len(onsets) > 1, "grid_unit: a single onset has no lattice to derive"
    gaps = Counter(round(b - a, 6) for a, b in zip(onsets, onsets[1:]) if b > a)
    return float(gaps.most_common(1)[0][0])


def surface(rows: list[Row]) -> Surface:
    """Continuity of the combined attack stream over the derived lattice."""
    grid = grid_unit(rows)
    onsets = sorted({round(r.offset, 6) for r in rows})
    first, last = onsets[0], onsets[-1]
    slots = int(round((last - first) / grid)) + 1
    taken = {int(round((o - first) / grid)) for o in onsets}
    widest, where, run = 0, first, 0
    for i in range(slots):
        run = 0 if i in taken else run + 1
        if run > widest:
            widest, where = run, first + (i - run + 1) * grid
    return Surface(grid=grid, slots=slots, filled=len(taken),
                   occupancy=round(len(taken) / slots, 4), longest_gap=widest,
                   gap_at=round(where, 4))


def compass(rows: list[Row]) -> dict[str, tuple[int, int, int]]:
    """{stream: (lowest midi, highest midi, note count)}, streams in entry order."""
    out: dict[str, tuple[int, int, int]] = {}
    for track in dict.fromkeys(r.track for r in rows):
        pitches = [r.midi for r in rows if r.track == track]
        out[track] = (min(pitches), max(pitches), len(pitches))
    return out


def durations(rows: list[Row]) -> list[tuple[str, int]]:
    """Note-value histogram, commonest first -- the currency profile."""
    counts = Counter(dur_name(round(r.duration, 6)) for r in rows)
    return counts.most_common()


def landmarks(rows: list[Row]) -> dict[str, Row]:
    """The registral extremes -- where a piece puts its ceiling and its floor is a
    structural fact even when nothing else about the form is known."""
    return {"climax": max(rows, key=lambda r: (r.midi, -r.offset)),
            "nadir": min(rows, key=lambda r: (r.midi, r.offset))}


def hygiene(rows: list[Row], surf: Surface) -> list[str]:
    """Encoding smells worth a human look, not faults. Two generalisable checks that
    between them catch a stuck/spurious MIDI note: a duration almost nothing else in
    the piece shares, and an onset stranded well clear of its predecessor."""
    counts = Counter(dur_name(round(r.duration, 6)) for r in rows)
    rare = sorted(name for name, n in counts.items() if n <= _RARE)
    out = [f"rare duration {name!r} ({counts[name]}x)" for name in rare]
    onsets = sorted({round(r.offset, 6) for r in rows})
    out += [f"stranded onset at {b:g} ({int(round((b - a) / surf.grid))} grid units clear)"
            for a, b in zip(onsets, onsets[1:])
            if (b - a) >= _ISOLATED * surf.grid]
    return out
