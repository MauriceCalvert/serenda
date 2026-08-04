"""Pure assembly of the inputs the NCT classifier needs (Tier 2, T3).

Ported from the retired `analysis/interpret/nct_context.py`. No DB, no IO (A008 functional
core): the build reads the rows and hands them here as plain tuples/lists.

Re-keyed voice -> STREAM. `bass_voice` and `ordered_voices` are gone: the first asked the same
question `interpret_read.lowest_stream` now answers, and the second duplicated
`interpret_read.by_stream`. Keeping either would have left two groupings of one movement's
notes that could order them differently (A007) -- and a positional neighbour read off the wrong
one silently measures the approach interval against a different note (#0193).

`chord_pcs_at` finds the harmony span covering an onset; `pedal_map` marks a bass tone sounding
a full bar (the R015 pedal exemption); `local_degree` reads a note's scale degree in the LOCAL
key of its bar.
"""
from __future__ import annotations

import bisect

from corpus.tools.canonical.decorate_music import degree, name_to_pc
from corpus.tools.canonical.decorate_read import DecoNote

_EPS = 1e-9


def chord_pcs_at(offset: float, onsets: list[float], ends: list[float],
                 pcs: list[frozenset[int]]) -> frozenset[int] | None:
    """Pitch-classes of the chord span covering ``offset`` (None if no span covers it).

    Coverage is HALF-OPEN, [onset, end): a note attacking exactly at a span's end belongs to
    whatever follows -- the next span via the bisect, or, since the beat-windowed identifier
    made withheld GAPS real, to no span at all. Under the retired gap-free tiling the end
    epsilon leaned the other way (`end + eps`) and it never mattered, because the next span's
    onset always caught the boundary note first; against a gap it served the EXPIRED chord's
    pitches, and span ends sit on exact dyadic beat boundaries, so on-beat attacks hit the
    equality systematically."""
    if not onsets:
        return None
    i = bisect.bisect_right(onsets, offset + _EPS) - 1
    if i < 0 or offset >= ends[i] - _EPS:
        return None
    return pcs[i]


def pedal_map(notes: list[DecoNote], bass: str | None,
              bar_len: float) -> dict[int, bool]:
    """note_id -> is a bass tone sounding at least one full bar (R015 pedal point).

    A note whose own length the corpus doubts (`duration_doubt`) cannot establish a pedal: its
    stored length is an inter-onset truncation, so "sounds a full bar" is not a fact about it.
    Reading it as a pedal would exempt it from R015 on the strength of a number the corpus
    already flagged as unreliable.
    """
    return {n.note_id: (n.actuator == bass and n.duration_doubt == 0
                        and n.duration >= bar_len - 1e-6) for n in notes}


def local_degree(bar: int | None, areas: list[tuple[int, int, str, str]],
                 midi: int) -> tuple[str | None, int | None, int | None]:
    """(local_key, scale-degree, inflection) of ``midi`` in the key area of its bar.

    A note with no bar has no local key: the corpus refused its movement's metre, so there is
    no bar to look the area up by. Withheld, never folded onto the nearest area.
    """
    if bar is None:
        return None, None, None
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
