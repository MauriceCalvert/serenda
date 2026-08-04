"""Per-movement rhythm / density decoration (`tMovementMetric`, `tDurHist`).

Ported from `analysis/decoration/metrics`. `note_density` = notes per whole note of
elapsed span; `harmonic_density` = slices (sonority changes) per whole note, i.e. the
rate of harmonic change. The per-stream durational histogram counts each note value.

One change beyond the re-keying: `span_bars` must cope with a NULL bar. The corpus
stores `bar` NULL for every note of a movement whose metre it cannot trust (92
movements on the 2026-08-03 corpus), so the old `max(n.bar for n in notes)` would raise
on them. `span_bars` is None there -- withheld like the rest of the metric layer, never
guessed from a note count.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass

from corpus.tools.canonical.decorate_rows import DecoRow

_TINY = 1e-9        # floor for the elapsed span, so a single-onset movement cannot divide by 0


@dataclass(frozen=True)
class MovementMetric:
    n_notes:          int
    span_bars:        int | None
    note_density:     float
    harmonic_density: float


def movement_metric(notes: list[DecoRow], n_slices: int) -> MovementMetric:
    """Aggregate density metrics for one movement (`n_slices` from the slice pass)."""
    assert notes, "movement_metric on an empty movement"
    assert n_slices >= 0, f"n_slices must be a count, got {n_slices}"
    start = min(n.offset for n in notes)
    end = max(n.offset + n.duration for n in notes)
    span = max(end - start, _TINY)
    bars = [n.bar for n in notes if n.bar is not None]
    return MovementMetric(
        n_notes=len(notes), span_bars=max(bars) if bars else None,
        note_density=round(len(notes) / span, 4),
        harmonic_density=round(n_slices / span, 4))


def dur_histogram(notes: list[DecoRow]) -> list[tuple[int, float, int]]:
    """(actuator, duration, count) rows -- the per-actuator note-value distribution."""
    counts: dict[tuple[int, float], int] = collections.Counter()
    for n in notes:
        counts[(n.actuator, round(n.duration, 6))] += 1
    return [(a, d, c) for (a, d), c in sorted(counts.items())]
