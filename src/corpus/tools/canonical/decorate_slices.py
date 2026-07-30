"""Sonority slices (`tSlice`): the salami-slice substrate Tier 2 segments over.

At each offset where the sounding pitch-set changes, the set of sounding pitch-classes,
its bass, and how many notes sound. Pure + deterministic. Ported unchanged from
`analysis/decoration/slices` apart from the row type -- slices are about pitch and time,
not about which line a note belongs to, so the voice->stream re-keying does not reach here.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.decorate_frames import frames
from corpus.tools.canonical.decorate_rows import DecoRow

_EPS = 1e-6


@dataclass(frozen=True)
class Slice:
    offset:     float
    pitchset:   str        # sorted unique pitch-classes, comma-joined
    bass_pc:    int
    n_sounding: int


def slices(notes: list[DecoRow]) -> list[Slice]:
    """One slice per offset at which the sounding set changes.

    An unchanged sounding set does not open a new slice, EXCEPT across a rest: silence
    breaks the sonority even when the same chord resumes after it.
    """
    out: list[Slice] = []
    prev_key: str | None = None
    prev_release = -1.0
    for t, sounding in frames(notes):
        pcs = sorted({n.midi % 12 for n in sounding})
        bass = min(sounding, key=lambda n: n.midi).midi % 12
        key = f"{pcs}|{bass}|{len(sounding)}"
        gap = t > prev_release + _EPS          # a rest broke the previous sonority
        prev_release = max(n.offset + n.duration for n in sounding)
        if key == prev_key and not gap:
            continue
        prev_key = key
        out.append(Slice(offset=round(t, 6), pitchset=",".join(map(str, pcs)),
                         bass_pc=bass, n_sounding=len(sounding)))
    return out
