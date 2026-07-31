"""Suspension detection from real sounding dissonance (Tier 2, T3, R015 suspension clause).

Ported from the retired `analysis/interpret/nct_suspension.py`, re-keyed voice -> STREAM and
reading `tVertical.actuator_hi`/`actuator_lo`.

A suspension is a VERTICAL event the per-onset role pass cannot see: a line consonant at its
onset is HELD (a tie) or re-struck at the SAME pitch into a STRONG beat where another line has
moved, so it now sounds a DISSONANCE, and it resolves DOWN by step. This reads the true interval
from Tier-1 ``tVertical`` -- not the note-derived ``tHarmony`` grid, which absorbs the suspended
tone and hides it -- so held suspensions the melodic proxy misses are caught.

TWO THINGS THE RE-KEY CHANGES. The metric weight now comes from the note's own stored
`beat_strength` rather than being recomputed from bar starts: phase 4 assigned `beat` from the
source's real metre map, and recomputing the position from the earliest onset per bar was an
approximation that broke on a bar resting through its downbeat (the #0214 fault, fixed in Tier 1
-- reproducing it here would reintroduce it one tier up). And a note whose own length the corpus
doubts cannot be shown to be HELD over the dissonance, so it is not read as one.
"""
from __future__ import annotations

import bisect

from corpus.tools.canonical.decorate_read import DecoNote

_STRONG = 0.75
_EPS = 1e-6


def suspensions(notes: list[DecoNote], verticals: list[tuple],
                departures: dict[int, int | None]) -> set[int]:
    """note_ids that are suspensions: held/re-struck into a strong-beat dissonance and
    resolving down a step. ``verticals`` = (offset, actuator_hi, actuator_lo, consonance).

    The strong-beat test reads `beat_strength` off the notes sounding at the offset, so a
    movement whose metre the corpus refused (every `beat_strength` NULL) yields no suspensions
    -- correct, since without a metre there is no strong beat to be suspended into.
    """
    idx = _stream_index(notes)
    same_prev = _same_as_prev(idx)
    out: set[int] = set()
    for offset, s_hi, s_lo, consonance in verticals:
        if consonance != "dissonant":
            continue
        candidates = [n for n in (_sounding(idx.get(s_hi), offset),
                                  _sounding(idx.get(s_lo), offset)) if n is not None]
        if not _strong_beat(candidates, offset):
            continue
        for n in candidates:
            if _prepared(n, offset, same_prev) and departures.get(n.note_id) in (-1, -2):
                out.add(n.note_id)
    return out


def _strong_beat(candidates: list[DecoNote], offset: float) -> bool:
    """Is this offset a strong beat, per the notes struck there?

    Only a note struck AT the offset carries that offset's weight -- a note held over from
    earlier carries its own onset's. So a dissonance formed entirely by held tones has no
    stated weight here and is not read as a suspension arrival.
    """
    struck = [n.beat_strength for n in candidates
              if abs(n.offset - offset) < _EPS and n.beat_strength is not None]
    return bool(struck) and max(struck) >= _STRONG


def _prepared(n: DecoNote, offset: float, same_prev: set[int]) -> bool:
    if n.offset < offset - _EPS:
        return n.duration_doubt == 0          # held over (a tie), on a trusted length
    return abs(n.offset - offset) < _EPS and n.note_id in same_prev   # re-struck same pitch


def _stream_index(notes: list[DecoNote]) -> dict[int, tuple[list[DecoNote], list[float]]]:
    by_stream: dict[int, list[DecoNote]] = {}
    for n in notes:
        by_stream.setdefault(n.actuator, []).append(n)
    return {s: (sorted(ns, key=lambda n: n.offset),
                [n.offset for n in sorted(ns, key=lambda n: n.offset)])
            for s, ns in by_stream.items()}


def _same_as_prev(idx: dict[int, tuple[list[DecoNote], list[float]]]) -> set[int]:
    out: set[int] = set()
    for ns, _onsets in idx.values():
        for i in range(1, len(ns)):
            if ns[i].midi == ns[i - 1].midi:
                out.add(ns[i].note_id)
    return out


def _sounding(entry: tuple[list[DecoNote], list[float]] | None,
              offset: float) -> DecoNote | None:
    if entry is None:
        return None
    ns, onsets = entry
    i = bisect.bisect_right(onsets, offset + _EPS) - 1
    if i < 0:
        return None
    n = ns[i]
    return n if offset < n.offset + n.duration - _EPS else None
