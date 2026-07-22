"""Vertical intervals between voices at common offsets (spec S1 ``tVertical``, D013).

At each sounding frame, every distinct pair of voices sounding gives one vertical:
the higher-pitched voice is ``voice_hi``, the semitone distance, its interval class,
and consonance. A voice sounding a chord is represented by its TOP pitch (the voice's
prevailing line). Grain is the common offset (where both sound), not the attack.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from analysis.decoration.music import consonance, interval_class
from analysis.decoration.rows import NoteRow
from analysis.decoration.slices import frames


@dataclass(frozen=True)
class Vertical:
    offset: float
    voice_hi: str
    voice_lo: str
    semitones: int
    interval_class: int
    consonance: str


def _voice_top(sounding: list[NoteRow]) -> dict[str, int]:
    """Each voice's representative (top) sounding MIDI at this frame."""
    top: dict[str, int] = {}
    for n in sounding:
        v = n.voice if n.voice is not None else "?"
        if v not in top or n.midi > top[v]:
            top[v] = n.midi
    return top


def verticals(notes: list[NoteRow]) -> list[Vertical]:
    """All distinct voice-pair verticals at every sounding frame."""
    out: list[Vertical] = []
    for t, sounding in frames(notes):
        top = _voice_top(sounding)
        for va, vb in combinations(sorted(top), 2):
            hi, lo = (va, vb) if top[va] >= top[vb] else (vb, va)
            semis = top[hi] - top[lo]
            out.append(Vertical(offset=round(t, 6), voice_hi=hi, voice_lo=lo,
                                semitones=semis, interval_class=interval_class(semis),
                                consonance=consonance(semis)))
    return out
