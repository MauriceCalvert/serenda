"""The shared sounding-frame sweep -- the common-offset grain (D013).

Ported from `analysis/decoration/slices.frames`, with `stream_top` lifted out of
`verticals` alongside it: slices, verticals and motion all need both, and the retired
layout had `motion` importing `verticals._voice_top` -- a private cross-import that this
split removes.

A "frame" is a boundary at which the sounding set may change, paired with the notes
sounding there. Grain is the common offset (where notes overlap), never the attack.
"""
from __future__ import annotations

import heapq

from corpus.tools.canonical.decorate_rows import DecoRow

_EPS = 1e-6


def frames(notes: list[DecoRow]) -> list[tuple[float, list[DecoRow]]]:
    """(offset, sounding notes) at each boundary where the sounding set may change.

    O((N + B) log N) sweep line: onsets advance an ordered pointer into the active set,
    and a min-heap on release evicts notes that have ended.
    """
    if not notes:
        return []
    by_onset = sorted(notes, key=lambda n: n.offset)
    bounds = sorted({n.offset for n in notes} | {n.offset + n.duration for n in notes})
    out: list[tuple[float, list[DecoRow]]] = []
    active: dict[int, DecoRow] = {}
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


def stream_top(sounding: list[DecoRow]) -> dict[int, int]:
    """Each actuator's representative (top) sounding MIDI at this frame.

    An actuator sounding a chord is represented by its highest pitch -- the line a
    listener tracks. There is no `None` case any more: an actuator identity is always
    present (it is a NOT NULL foreign key), where the retired voice column could be NULL
    and fell back to '?'.
    """
    top: dict[int, int] = {}
    for n in sounding:
        if n.actuator not in top or n.midi > top[n.actuator]:
            top[n.actuator] = n.midi
    return top
