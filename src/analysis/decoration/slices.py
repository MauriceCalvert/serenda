"""Sonority slices (spec S1: ``vSlice``). The salami-slice substrate Tier 2 segments
over: at each offset where the sounding pitch-set changes, the set of sounding
pitch-classes, its bass, and how many notes sound. Pure + deterministic.
"""
from __future__ import annotations

import heapq
from dataclasses import dataclass

from analysis.decoration.rows import NoteRow

_EPS = 1e-6


@dataclass(frozen=True)
class Slice:
    offset: float
    pitchset: str        # sorted unique pitch-classes, comma-joined
    bass_pc: int
    n_sounding: int


def frames(notes: list[NoteRow]) -> list[tuple[float, list[NoteRow]]]:
    """(offset, sounding notes) at each boundary where the sounding set may change --
    the shared sweep for slices, verticals and motion (D013 common-offset grain).

    O((N + B) log N) sweep line: onsets advance an ordered pointer into the active set;
    a min-heap on release evicts notes that have ended. Replaces the O(N*B) rescan."""
    if not notes:
        return []
    by_onset = sorted(notes, key=lambda n: n.offset)
    bounds = sorted({n.offset for n in notes} | {n.offset + n.duration for n in notes})
    out: list[tuple[float, list[NoteRow]]] = []
    active: dict[int, NoteRow] = {}
    releases: list[tuple[float, int]] = []      # (release, note_id) min-heap
    ptr = 0
    for t in bounds[:-1]:
        while ptr < len(by_onset) and by_onset[ptr].offset <= t + _EPS:
            n = by_onset[ptr]
            active[n.note_id] = n
            heapq.heappush(releases, (n.offset + n.duration, n.note_id))
            ptr += 1
        while releases and releases[0][0] <= t + _EPS:
            _, nid = heapq.heappop(releases)
            active.pop(nid, None)
        if active:
            out.append((t, list(active.values())))
    return out


def slices(notes: list[NoteRow]) -> list[Slice]:
    """Emit one slice per offset at which the sounding set changes."""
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
            continue                           # sounding set unchanged -- not a new slice
        prev_key = key
        out.append(Slice(offset=round(t, 6), pitchset=",".join(map(str, pcs)),
                         bass_pc=bass, n_sounding=len(sounding)))
    return out
