"""Crossing between two PARTS: how often, how long, and with what note-level cues to tell the lines apart.

Definitions (`docs/Tier4_Specs/nvoice_parts_census.md` S3-S4). The pair's HOME ORDER is the sign of the
time-weighted median of pitch(a) - pitch(b) over the time both sound: a fact about this movement, never a
rank. A slice with the opposite sign is INVERTED; a unison is neither. A CROSSING is a maximal run of
inverted slices -- a slice where either part is silent, or a unison, neither breaks nor extends it; a
both-sounding slice in home order ends it. At a crossing's first inverted slice, within one window
either side, three cues are read: ASYNCHRONY (the share of the two parts' onsets that are not common),
CONTRARY (the two moved in opposite directions into it, from the both-sounding slice just before, when
that lies within the window) and ONE HOLDS (one part is still while the other moves). Timbre, articulation and pan are not in the notes and are not measured here.
"""
from __future__ import annotations

import bisect
import statistics
from dataclasses import dataclass
from typing import Sequence

from nvoice_formation import CensusParams
from nvoice_parts_piece import PartsPiece
from nvoice_voice_bar import Stream


@dataclass(frozen=True)
class Crossing:
    start: float
    length_beats: float
    beats_in_bar: float          # beats in the bar the crossing starts in: a crossing that long is an exchange
    asynchrony: float | None     # None: neither part attacks in the window
    contrary: bool | None        # None: no earlier slice in which both sound
    one_holds: bool


@dataclass(frozen=True)
class PairStats:
    a: str
    b: str
    topology: str
    both_time: float
    inverted_time: float
    unison_time: float
    octave_time: float           # both-sounding time within `proximity_semitones`
    both_bars: int
    crossings: tuple[Crossing, ...]


def _weighted_median(values: Sequence[tuple[int, float]]) -> float:
    """The LOWER time-weighted median."""
    ordered, acc = sorted(values), 0.0
    half = sum(w for _, w in ordered) / 2
    for value, weight in ordered:
        acc += weight
        if acc >= half:
            return value
    return ordered[-1][0]


def home_sign(piece: PartsPiece, a: int, b: int, both: Sequence[int]) -> int:
    """+1 when a sits above b at home, -1 below; antisymmetric, so (a, b) and (b, a) always disagree.

    The sign of the time-weighted median of pitch(a) - pitch(b). When the median sits on or straddles a
    unison (its lower and upper values do not share a sign), the side the pair spends longer on decides;
    then the parts' note medians; then map order (the earlier part above)."""
    diffs = [(piece.pitch[k][a] - piece.pitch[k][b], piece.weights[k]) for k in both]
    low, high = _weighted_median(diffs), -_weighted_median([(-d, w) for d, w in diffs])
    if low > 0 or high < 0:
        return 1 if low > 0 else -1
    lean = sum(w for d, w in diffs if d > 0) - sum(w for d, w in diffs if d < 0)
    lean = lean or (statistics.median(n.pitch for n in piece.streams[a].notes)
                    - statistics.median(n.pitch for n in piece.streams[b].notes)) or (b - a)
    return 1 if lean > 0 else -1


def _onsets_in(stream: Stream, lo: float, hi: float) -> list[float]:
    return list(stream.onsets[bisect.bisect_left(stream.onsets, lo):bisect.bisect_left(stream.onsets, hi)])


def _cues(piece: PartsPiece, a: int, b: int, first: int, before: int | None, p: CensusParams) -> Crossing:
    """The cues at a crossing's first inverted slice; `before` is the both-sounding slice just before it."""
    t0, window = piece.starts[first], p.cue_window_beats * piece.bar_beats[piece.bars[first]]
    before = before if before is not None and t0 - piece.starts[before] <= window else None
    on_a = _onsets_in(piece.streams[a], t0 - window, t0 + window)
    on_b = _onsets_in(piece.streams[b], t0 - window, t0 + window)
    common = sum(1 for t in on_a if any(abs(t - u) <= p.coincidence_tolerance for u in on_b))
    union = len(on_a) + len(on_b) - common
    contrary = None
    if before is not None:
        moves = [piece.pitch[first][x] - piece.pitch[before][x] for x in (a, b)]
        contrary = moves[0] * moves[1] < 0
    holds = (not on_a and len(on_b) >= 2) or (not on_b and len(on_a) >= 2)
    bar = piece.bars[first]
    return Crossing(t0, 0.0, piece.bar_len(bar) / piece.bar_beats[bar],
                    (len(on_a) + len(on_b) - 2 * common) / union if union else None, contrary, holds)


def pair_stats(piece: PartsPiece, a: int, b: int, p: CensusParams) -> PairStats:
    both = [k for k, row in enumerate(piece.pitch) if row[a] is not None and row[b] is not None]
    names = (piece.parts[a].name, piece.parts[b].name, piece.topology(a, b))
    if not both:
        return PairStats(*names, 0.0, 0.0, 0.0, 0.0, 0, ())
    home = home_sign(piece, a, b, both)
    diff = {k: (piece.pitch[k][a] - piece.pitch[k][b]) * home for k in both}
    crossings, run, run_time, previous = [], None, 0.0, None
    for k in both + [None]:
        if k is not None and diff[k] < 0:
            run, run_time = (_cues(piece, a, b, k, previous, p), 0.0) if run is None else (run, run_time)
            run_time += piece.weights[k] / piece.bar_beats[piece.bars[k]]
        elif (k is None or diff[k] > 0) and run is not None:
            crossings.append(Crossing(run.start, run_time, run.beats_in_bar, run.asynchrony, run.contrary, run.one_holds))
            run = None
        previous = k
    weight = piece.weights
    return PairStats(*names, sum(weight[k] for k in both), sum(weight[k] for k in both if diff[k] < 0),
                     sum(weight[k] for k in both if diff[k] == 0),
                     sum(weight[k] for k in both if abs(diff[k]) <= p.proximity_semitones),
                     len({piece.bars[k] for k in both}), tuple(crossings))
