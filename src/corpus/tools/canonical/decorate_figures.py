"""Geometric figure shapes + sequence candidates (`tFigureShape`, `tSequenceCand`).

Ported from `analysis/decoration/figures`. Deterministic under a fixed algorithm, so
Tier 1 -- but these are *geometric labels*, not the interpretive claim that a listener
groups a figure or hears a sequence (that is Tier 2).

Windows run within a STREAM. Where a stream carries two lines the window can straddle
both, so a shape may describe a zig-zag between them rather than one line's motion --
the same polyphonic-stream caveat `mel_doubt` names for the line pass. Left as a
geometric fact here rather than filtered: Tier 2 is where the interpretive claim is made,
and it can consult `mel_doubt` on the notes involved.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_rows import DecoRow, by_stream

_WINDOW = 4     # notes per figure-shape window (3 successive intervals)
_STEP = 2       # semitones; <= a whole tone is a step
_UNIT = 3       # intervals per sequence unit


@dataclass(frozen=True)
class FigureShape:
    actuator: int
    off_lo: float
    off_hi: float
    shape:  str


@dataclass(frozen=True)
class SequenceCand:
    actuator:      int
    off_lo:        float
    off_hi:        float
    transposition: int
    period:        float


def figure_shapes(notes: list[DecoRow]) -> list[FigureShape]:
    """Non-overlapping fixed windows, each classified to one geometric shape."""
    out: list[FigureShape] = []
    for actuator, ns in sorted(by_stream(notes).items()):
        for i in range(0, len(ns) - _WINDOW + 1, _WINDOW):
            win = ns[i:i + _WINDOW]
            iv = [win[j + 1].midi - win[j].midi for j in range(_WINDOW - 1)]
            out.append(FigureShape(actuator, win[0].offset,
                                   win[-1].offset + win[-1].duration, _shape(iv)))
    return out


def sequence_candidates(notes: list[DecoRow]) -> list[SequenceCand]:
    """A unit of 3 intervals immediately repeated at a constant transposition = a
    rosalia candidate (transposition and period reported)."""
    out: list[SequenceCand] = []
    span = 2 * _UNIT
    for actuator, ns in sorted(by_stream(notes).items()):
        iv = [ns[j + 1].midi - ns[j].midi for j in range(len(ns) - 1)]
        for i in range(len(ns) - span):
            repeated = iv[i:i + _UNIT] == iv[i + _UNIT:i + span]
            shifted = ns[i + _UNIT].midi - ns[i].midi
            if repeated and shifted != 0:
                out.append(SequenceCand(
                    actuator, ns[i].offset, ns[i + span].offset + ns[i + span].duration,
                    transposition=shifted,
                    period=round(ns[i + _UNIT].offset - ns[i].offset, 6)))
    return out


def _shape(iv: list[int]) -> str:
    if all(x == 0 for x in iv):
        return "hold"
    moving = [x for x in iv if x != 0]
    if all(abs(x) <= _STEP for x in iv):
        dirs = {(x > 0) - (x < 0) for x in moving}
        return "scale" if len(dirs) == 1 else "neighbour" if sum(iv) == 0 else "walk"
    if all(abs(x) >= 3 for x in moving):
        return "arpeggio"
    return "leap"
