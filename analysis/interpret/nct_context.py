"""Pure assembly of the inputs the NCT classifier needs, from Tier-1/Tier-2 rows.

No DB, no IO (A008 functional core): the driver reads the rows and hands them here as
plain tuples/lists. ``chord_pcs_at`` finds the harmony span covering an onset;
``bass_voice`` picks the lowest-mean-pitch line (the pedal-bearing voice);
``ordered_voices`` groups a piece's notes by voice in the Tier-1 onset order so
approach/departure intervals read off; ``local_degree`` reads a note's scale degree in
the LOCAL key of its bar (spec T3 local-key enrichment).
"""
from __future__ import annotations

import bisect

from analysis.decoration.music import degree, name_to_pc
from analysis.decoration.rows import NoteRow

_EPS = 1e-9


def chord_pcs_at(offset: float, onsets: list[float], ends: list[float],
                 pcs: list[frozenset[int]]) -> frozenset[int] | None:
    """Pitch-classes of the chord span covering ``offset`` (None if no span covers it)."""
    if not onsets:
        return None
    i = bisect.bisect_right(onsets, offset + _EPS) - 1
    if i < 0 or offset >= ends[i] + _EPS:
        return None
    return pcs[i]


def bass_voice(notes: list[NoteRow]) -> str | None:
    """The voice whose notes have the lowest mean MIDI -- the pedal-bearing line."""
    sums: dict[str | None, list[int]] = {}
    for n in notes:
        acc = sums.setdefault(n.voice, [0, 0])
        acc[0] += n.midi
        acc[1] += 1
    if not sums:
        return None
    return min(sums, key=lambda v: sums[v][0] / sums[v][1])


def ordered_voices(notes: list[NoteRow]) -> dict[str | None, list[NoteRow]]:
    """Notes grouped by voice, each list in the Tier-1 (offset, midi) order."""
    by_voice: dict[str | None, list[NoteRow]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    for vn in by_voice.values():
        vn.sort(key=lambda n: (n.offset, n.midi))
    return by_voice


def pedal_map(notes: list[NoteRow], bass: str | None, bar_len: float) -> dict[int, bool]:
    """note_id -> is a bass tone sounding at least one full bar (R015 pedal point)."""
    return {n.note_id: n.voice == bass and n.duration >= bar_len - 1e-6 for n in notes}


def local_degree(bar: int, areas: list[tuple[int, int, str, str]],
                 midi: int) -> tuple[str | None, int | None, int | None]:
    """(local_key, scale-degree, inflection) of ``midi`` in the key area of its bar."""
    area = _area_at(bar, areas)
    if area is None:
        return None, None, None
    key, mode = area
    deg, infl = degree(midi, name_to_pc(key.split()[0]), mode)
    return key, deg, infl


def _area_at(bar: int, areas: list[tuple[int, int, str, str]]) -> tuple[str, str] | None:
    for lo, hi, key, mode in areas:
        if lo <= bar <= hi:
            return key, mode
    return (areas[-1][2], areas[-1][3]) if areas else None
