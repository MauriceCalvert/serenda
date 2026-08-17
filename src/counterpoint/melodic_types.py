# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Shared type for the melodic-derived layer (design S5), split out to break the
melodic.py <-> builder import cycle (M008)."""

import math
from dataclasses import dataclass, field
from fractions import Fraction

from ortools.sat.python import cp_model

from common.constants import PIECE_VERTICAL_MIN_DURATION


@dataclass  # L022-exempt: mutable per-voice accumulator, populated by the builders
class Melodic:
    """Per-voice, per-cell melodic handles. Index c runs 0..n-1; transition-based
    booleans are False at c=0 (no predecessor)."""
    step_into: list[list[cp_model.IntVar]] = field(default_factory=list)       # attack & |move in|in{1,2}
    down_step_into: list[list[cp_model.IntVar]] = field(default_factory=list)  # attack & move in in{-1,-2}
    moved: list[list[cp_model.IntVar]] = field(default_factory=list)           # midi changed at c
    up: list[list[cp_model.IntVar]] = field(default_factory=list)              # midi rose at c
    res_down: list[list[cp_model.IntVar]] = field(default_factory=list)        # note at c resolves down-step
    left_step: list[list[cp_model.IntVar]] = field(default_factory=list)       # note at c left by step
    long_note: list[list[cp_model.IntVar]] = field(default_factory=list)       # note at c spans >=1/8


def weight_cells(unit: Fraction) -> int:
    """Cells a note must span to clear the >=1/8 weight gate: ceil((1/8)/unit)."""
    return math.ceil(PIECE_VERTICAL_MIN_DURATION / unit)
