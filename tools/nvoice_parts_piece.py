"""A movement as the parts census reads it: mapped PARTS (never ranks) and one slice timeline under them.

The BAR CLOCK is piecewise: the movement's metre from its start, each `tMovementMetre` change from its
own time, bar lines every bar length inside each segment and at every segment start (a change off the
previous grid closes a short bar there; an anacrusis row -- BWV 245.11's 4/4 row at a quarter --
makes the pickup bar 1, as the corpus's own bar column does). Bars run from the one holding the first onset
(a count-in bar in which no part sounds -- BWV 1039.2, Vivaldi RV120 -- is not the music's) to the one holding
the last.

The union of every part's onsets, plus every bar line, cuts the movement into SLICES; a slice never
crosses a bar line, so a bar's share of anything is a sum of its own slices. In each slice a part
sounds its highest pitch at the slice's start (`nvoice_voice_bar.sounding`: a note lasts from its onset
to min(onset + gate, the part's next onset)) or is silent. Every pair measure reads this one table.

Part order is the MAP's order, and a part keeps its name when it crosses another: nothing here sorts
parts by pitch.
"""
from __future__ import annotations

import bisect
from dataclasses import dataclass
from typing import Mapping, Sequence

from nvoice_formation import TOPOLOGY_AMBIGUOUS
from nvoice_part_map import MappedPart, PartMapEntry
from nvoice_settings import COMPOUND_BEAT_UNITS, EPS, ONSET_DECIMALS
from nvoice_stream_read import TickNote, stream_of
from nvoice_voice_bar import Stream, sounding

PAIR_DISTINCT = "distinct"          # different bodies
PAIR_SHARED_SPLIT = "shared_split"  # one body, different divisions (manuals / pedal)
PAIR_SHARED = "shared"              # one body, one division
PAIR_AMBIGUOUS = "ambiguous"        # the formation's scoring is unknown


@dataclass(frozen=True)
class PartsPiece:
    label: str
    composer: str
    formation: str
    ambiguous: bool
    bar_lines: tuple[float, ...]                     # n_bars + 1: each bar's start, then the end
    bar_beats: tuple[float, ...]                     # each bar's beat, in whole notes
    bar_metres: tuple[tuple[int, int], ...]          # each bar's metre (num, den): the clock `bar_beats` is read on
    parts: tuple[MappedPart, ...]
    streams: tuple[Stream, ...]
    starts: tuple[float, ...]                        # slice start times
    weights: tuple[float, ...]                       # slice durations
    bars: tuple[int, ...]                            # slice -> 0-based bar
    pitch: tuple[tuple[int | None, ...], ...]        # [slice][part] -> sounding pitch, or None

    @property
    def n_bars(self) -> int:
        return len(self.bar_beats)

    def bar_start(self, bar: int) -> float:
        return self.bar_lines[bar]

    def bar_len(self, bar: int) -> float:
        return self.bar_lines[bar + 1] - self.bar_lines[bar]

    def topology(self, a: int, b: int) -> str:
        pa, pb = self.parts[a], self.parts[b]
        if self.ambiguous:
            return PAIR_AMBIGUOUS
        if pa.body != pb.body:
            return PAIR_DISTINCT
        return PAIR_SHARED_SPLIT if pa.division and pb.division and pa.division != pb.division else PAIR_SHARED


def beat_of(metre: tuple[int, int]) -> float:
    """The felt beat: a dotted unit in a compound metre (6/8, 9/8, 12/8), else the denominator's unit."""
    num, den = metre
    compound = num > COMPOUND_BEAT_UNITS and num % COMPOUND_BEAT_UNITS == 0
    return (COMPOUND_BEAT_UNITS if compound else 1) / den


def bar_clock(metre: tuple[int, int], changes: Sequence[tuple[float, int, int]],
              last_onset: float) -> tuple[tuple[float, ...], tuple[tuple[int, int], ...]]:
    """(bar lines incl. the end, metre per bar) for the metre and its changes, up to the bar of the last onset."""
    segments = {0.0: metre}
    segments.update({round(t, ONSET_DECIMALS): (n, d) for t, n, d in changes if t < last_onset + EPS})
    starts = sorted(segments)
    lines, metres = [], []
    for i, start in enumerate(starts):
        stop = starts[i + 1] if i + 1 < len(starts) else float("inf")
        num, den = segments[start]
        t = start
        while t < stop - EPS and t <= last_onset + EPS:
            lines.append(t)
            metres.append((num, den))
            t += num / den
    last = segments[max(s for s in starts if s <= lines[-1] + EPS)]
    return tuple(lines) + (lines[-1] + last[0] / last[1],), tuple(metres)


def bar_lines(metre: tuple[int, int], changes: Sequence[tuple[float, int, int]],
              last_onset: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """(bar lines incl. the end, beat per bar) for the metre and its changes, up to the bar of the last onset."""
    lines, metres = bar_clock(metre, changes, last_onset)
    return lines, tuple(beat_of(m) for m in metres)


def build_piece(entry: PartMapEntry, rows: Mapping[int, Sequence[TickNote]], ppq: int, metre: tuple[int, int],
                changes: Sequence[tuple[float, int, int]], composer: str, topology: str) -> PartsPiece:
    assert not entry.refused, f"{entry.address.label}: a refused movement is never measured ({entry.refused})"
    streams = tuple(stream_of(p.actuator, rows[p.actuator], ppq) for p in entry.parts)
    lines, metres = bar_clock(metre, changes, max(n.off for s in streams for n in s.notes))
    first = bisect.bisect_right(lines, min(s.onsets[0] for s in streams) + EPS) - 1
    lines, metres = lines[first:], metres[first:]    # a count-in bar where no part sounds is not the music's
    beats = tuple(beat_of(m) for m in metres)
    end = lines[-1]
    cuts = {round(t, ONSET_DECIMALS) for s in streams for t in s.onsets if t < end - EPS}
    starts = sorted(cuts | {round(t, ONSET_DECIMALS) for t in lines[:-1]})
    weights = [b - a for a, b in zip(starts, starts[1:] + [end])]
    pitch = []
    for t in starts:
        heard = [sounding(s, t) for s in streams]
        pitch.append(tuple(n.pitch if n is not None else None for n in heard))
    return PartsPiece(entry.address.label, composer, entry.formation, topology == TOPOLOGY_AMBIGUOUS, lines, beats,
                      metres, entry.parts, streams, tuple(starts), tuple(weights),
                      tuple(bisect.bisect_right(lines, t + EPS) - 1 for t in starts), tuple(pitch))
