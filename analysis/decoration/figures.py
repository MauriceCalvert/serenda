"""Geometric figure shapes + sequence candidates (spec S1 ``tFigureShape`` /
``tSequenceCand``). Deterministic under a fixed algorithm, so Tier 1 -- but these are
*geometric labels*, not the interpretive claim that a listener groups a figure or
hears a sequence (that is Tier 2).
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.decoration.rows import NoteRow

_WINDOW = 4     # notes per figure-shape window (3 successive intervals)
_STEP = 2


@dataclass(frozen=True)
class FigureShape:
    voice: str
    off_lo: float
    off_hi: float
    shape: str


@dataclass(frozen=True)
class SequenceCand:
    voice: str
    off_lo: float
    off_hi: float
    transposition: int
    period: float


def _by_voice(notes: list[NoteRow]) -> dict[str, list[NoteRow]]:
    out: dict[str, list[NoteRow]] = {}
    for n in sorted(notes, key=lambda n: (n.offset, n.midi)):
        out.setdefault(n.voice if n.voice is not None else "?", []).append(n)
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


def figure_shapes(notes: list[NoteRow]) -> list[FigureShape]:
    """Non-overlapping fixed windows, each classified to one geometric shape."""
    out: list[FigureShape] = []
    for voice, ns in _by_voice(notes).items():
        for i in range(0, len(ns) - _WINDOW + 1, _WINDOW):
            win = ns[i:i + _WINDOW]
            iv = [win[j + 1].midi - win[j].midi for j in range(_WINDOW - 1)]
            out.append(FigureShape(voice, win[0].offset,
                                   win[-1].offset + win[-1].duration, _shape(iv)))
    return out


def sequence_candidates(notes: list[NoteRow]) -> list[SequenceCand]:
    """A unit of 3 intervals immediately repeated at a constant transposition = a
    rosalia candidate (transposition and period reported)."""
    out: list[SequenceCand] = []
    for voice, ns in _by_voice(notes).items():
        iv = [ns[j + 1].midi - ns[j].midi for j in range(len(ns) - 1)]
        for i in range(len(ns) - 6):
            if iv[i:i + 3] == iv[i + 3:i + 6] and (ns[i + 3].midi - ns[i].midi) != 0:
                out.append(SequenceCand(
                    voice, ns[i].offset, ns[i + 6].offset + ns[i + 6].duration,
                    transposition=ns[i + 3].midi - ns[i].midi,
                    period=round(ns[i + 3].offset - ns[i].offset, 6)))
    return out
