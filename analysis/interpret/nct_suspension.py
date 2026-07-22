"""Suspension detection from real sounding dissonance (spec T3, R015 suspension clause).

A suspension is a VERTICAL event the per-onset role pass cannot see: a voice consonant
at its onset is HELD (a tie) or re-struck at the SAME pitch into a STRONG beat where
another voice has moved, so it now sounds a DISSONANCE, and it resolves DOWN by step.
This reads the true interval from Tier-1 ``tVertical`` -- not the note-derived
``tHarmony`` grid, which absorbs the suspended tone and hides it -- so held suspensions
the melodic proxy misses are caught. Pure + deterministic.
"""
from __future__ import annotations

import bisect

from analysis.decoration.music import beat_strength
from analysis.decoration.rows import NoteRow

_STRONG = 0.75
_EPS = 1e-6


def suspensions(notes: list[NoteRow], verticals: list[tuple], departures: dict[int, int],
                timenum: int, timeden: int) -> set[int]:
    """note_ids that are suspensions: held/re-struck into a strong-beat dissonance and
    resolving down a step. ``verticals`` = (offset, voice_hi, voice_lo, consonance)."""
    idx = _voice_index(notes)
    same_prev = _same_as_prev(idx)
    starts = _bar_starts(notes)
    out: set[int] = set()
    for offset, vhi, vlo, cons in verticals:
        if cons != "dissonant":
            continue
        if beat_strength(_pos(offset, starts), timenum, timeden) < _STRONG:
            continue
        for v in (vhi, vlo):
            n = _sounding(idx.get(v), offset)
            if n is not None and _prepared(n, offset, same_prev) \
                    and departures.get(n.note_id) in (-1, -2):
                out.add(n.note_id)
    return out


def _prepared(n: NoteRow, offset: float, same_prev: set[int]) -> bool:
    if n.offset < offset - _EPS:
        return True                                          # held over (a tie)
    return abs(n.offset - offset) < _EPS and n.note_id in same_prev   # re-struck same pitch


def _voice_index(notes: list[NoteRow]) -> dict:
    by_voice: dict = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for v in by_voice:
        by_voice[v].sort(key=lambda n: n.offset)
        by_voice[v] = (by_voice[v], [n.offset for n in by_voice[v]])
    return by_voice


def _same_as_prev(idx: dict) -> set[int]:
    out: set[int] = set()
    for ns, _onsets in idx.values():
        for i in range(1, len(ns)):
            if ns[i].midi == ns[i - 1].midi:
                out.add(ns[i].note_id)
    return out


def _sounding(entry, offset: float) -> NoteRow | None:
    if entry is None:
        return None
    ns, onsets = entry
    i = bisect.bisect_right(onsets, offset + _EPS) - 1
    if i < 0:
        return None
    n = ns[i]
    return n if offset < n.offset + n.duration - _EPS else None


def _bar_starts(notes: list[NoteRow]) -> list[float]:
    starts: dict[int, float] = {}
    for n in notes:
        if n.bar not in starts or n.offset < starts[n.bar]:
            starts[n.bar] = n.offset
    return sorted(starts.values())


def _pos(offset: float, starts: list[float]) -> float:
    i = bisect.bisect_right(starts, offset + _EPS) - 1
    return offset - starts[i] if i >= 0 else 0.0
