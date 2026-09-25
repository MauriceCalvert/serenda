"""A LINE as the anti-copy gate reads it: the highest pitch at each onset, bar by bar.

The gate compares a composed line with Bach's in two readings, both of this one line
(`docs/Tier3_Design/cello_prelude_passage.md` S7.8). A bar's CONTOUR is the signs of its
successive intervals, so it survives transposition and a copy re-laid in another key is still
seen; the EXACT INTERVAL run is the longest stretch of identical successive semitone intervals the
two lines share, anywhere, across bar lines. Chords are read as their top note, the line a
listener follows (the violin's V1 reading, `violin_prelude.md` S6.6).
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from difflib import SequenceMatcher
from fractions import Fraction

from analysis.io.note_reader import load_note


@dataclass(frozen=True)
class Line:
    """The top pitch at each onset, in onset order, bar by bar: bar 1 is `bars[0]`; a bar with no onset is empty."""
    bars: tuple[tuple[int, ...], ...]

    @property
    def pitches(self) -> tuple[int, ...]:
        return tuple(pitch for bar in self.bars for pitch in bar)


def line_of(events: Iterable[tuple[int, Fraction, int]]) -> Line:
    """(bar, onset, pitch) events as a Line: the highest pitch sounding at each onset."""
    top: dict[tuple[int, Fraction], int] = {}
    for bar, onset, pitch in events:
        assert bar >= 1, f"an event at onset {onset} lies in bar {bar}; bars are 1-based"
        top[(bar, onset)] = max(pitch, top.get((bar, onset), pitch))
    assert top, "a line needs at least one note; the events were empty"
    bars: list[list[int]] = [[] for _ in range(max(bar for bar, _onset in top))]
    for (bar, _onset), pitch in sorted(top.items()):
        bars[bar - 1].append(pitch)
    return Line(bars=tuple(tuple(bar) for bar in bars))


def note_line(path: str) -> Line:
    """A composed `.note` file (either dialect `analysis.io.note_reader` reads) as a Line."""
    rows = load_note(path).rows
    return line_of((row.bar, Fraction(row.offset), row.midi) for row in rows)


def contour(pitches: tuple[int, ...]) -> tuple[int, ...]:
    """The signs of successive intervals: +1 up, -1 down, 0 repeated."""
    return tuple((b > a) - (b < a) for a, b in zip(pitches, pitches[1:]))


def intervals(line: Line) -> tuple[int, ...]:
    """The line's successive semitone intervals, across bar lines."""
    pitches = line.pitches
    return tuple(b - a for a, b in zip(pitches, pitches[1:]))


def longest_common_run(ours: tuple[int, ...], theirs: tuple[int, ...]) -> tuple[int, int, int]:
    """(length, start in ours, start in theirs) of the longest run of equal consecutive values the two share."""
    match = SequenceMatcher(None, ours, theirs, autojunk=False).find_longest_match(0, len(ours), 0, len(theirs))
    return match.size, match.a, match.b


def contour_runs(ours: Line, theirs: Line, *, least: int) -> tuple[tuple[int, int, int], ...]:
    """Every MAXIMAL run of at least `least` consecutive bars whose contours are equal, as (our first bar, their
    first bar, bars), both 1-based. A bar with fewer than two onsets has no contour and never matches."""
    ours_c = [contour(bar) for bar in ours.bars]
    theirs_c = [contour(bar) for bar in theirs.bars]

    def same(i: int, j: int) -> bool:
        return 0 <= i < len(ours_c) and 0 <= j < len(theirs_c) and bool(ours_c[i]) and ours_c[i] == theirs_c[j]

    runs: list[tuple[int, int, int]] = []
    for i in range(len(ours_c)):
        for j in range(len(theirs_c)):
            if not same(i, j) or same(i - 1, j - 1):
                continue
            length = 1
            while same(i + length, j + length):
                length += 1
            if length >= least:
                runs.append((i + 1, j + 1, length))
    return tuple(runs)
