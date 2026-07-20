"""Seatable spun-cell selection for the device_schedule Form (finding 0163).

The Form's SPIN seats the drawn cell per bar with a seat that RESERVES the cell's reach both ways
(``figuration_spun_gesture._bar_bases``); a cell whose downward reach is too wide for the figure
voice's compass in some key/degree cannot be octave-placed and the seat aborts (~9% of seeds x keys).
This module chooses, against the REAL grid, the top-ranked kopfmotiv whose cell seats -- fixing
feasibility at the DRAW (L021), the same shape as #0164's kopfmotiv re-draw for the fortspinnung Form.

Kept out of ``device_schedule_model`` (which already carries the model orchestration) so the new logic
lives in its own module (M008), exactly as #0164 put its seatable-subject draw in a sibling module.
"""
from __future__ import annotations

import dataclasses
import random

from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from figuration.figuration_spun_gesture import cell_seats_spans
from subject_generator.spun_cell import generate_subject_cell
from theory.metre import bar_length


def seat_spun_cell(
    *,
    brief: ResolvedBrief,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    probe: GestureCell,
    cell_rng_salt: int,
) -> list[FigurationSpec]:
    """Choose the spun cell so its figure seats in compass on EVERY spun bar, then carry it on the
    spans (#0163). The grid, roles and voice compasses are cell-INDEPENDENT, so the *probe*-cell spans
    already built them; here the top-ranked SEATABLE kopfmotiv is drawn against that real grid (the
    same seed stream as the probe, so it returns the probe when the probe already seats) and, only when
    it differs from the probe, swapped onto every spun spec. The head-descent intro carries no
    ``spun_cell`` and is left alone. Byte-identical whenever the probe already seats."""
    bl = bar_length(metre=brief.metre)
    cell: GestureCell = generate_subject_cell(
        brief=brief, rng=random.Random(brief.seed + cell_rng_salt),
        seats=lambda c: cell_seats_spans(
            cell=c, figurations=figurations, harmonic_grid=harmonic_grid,
            scoring=scoring, bar_length=bl),
    )
    if cell == probe:
        return figurations
    return [
        dataclasses.replace(f, spun_cell=cell) if f.spun_cell is not None else f
        for f in figurations
    ]
