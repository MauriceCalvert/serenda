"""Per-piece rhythm / density decoration (spec S1 ``tPieceMetric`` + ``tDurHist``).

``note_density`` = notes per whole note of elapsed span; ``harmonic_density`` = slices
(sonority changes) per whole note -- the rate of harmonic change. The per-voice
durational histogram counts each distinct note value. Pure + deterministic.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass

from analysis.decoration.rows import NoteRow


@dataclass(frozen=True)
class PieceMetric:
    n_notes: int
    span_bars: int
    note_density: float
    harmonic_density: float


def piece_metric(notes: list[NoteRow], n_slices: int) -> PieceMetric:
    """Aggregate density metrics for one piece (``n_slices`` from the slice pass)."""
    assert notes, "piece_metric on an empty piece"
    start = min(n.offset for n in notes)
    end = max(n.offset + n.duration for n in notes)
    span = max(end - start, 1e-9)
    return PieceMetric(
        n_notes=len(notes), span_bars=max(n.bar for n in notes),
        note_density=round(len(notes) / span, 4),
        harmonic_density=round(n_slices / span, 4))


def dur_histogram(notes: list[NoteRow]) -> list[tuple[str, float, int]]:
    """(voice, duration, count) rows -- the per-voice note-value distribution."""
    counts: dict[tuple[str, float], int] = collections.Counter()
    for n in notes:
        voice = n.voice if n.voice is not None else "?"
        counts[(voice, round(n.duration, 6))] += 1
    return [(v, d, c) for (v, d), c in sorted(counts.items())]
