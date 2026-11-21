"""Retain the accidentals of planned certified organ statements."""

from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicGrid
from common.domain_chordal import Line
from theory.grid_harmony import natural_scale_pcs, slot_at


@dataclass(frozen=True)
class Excursion:
    bars: int
    lines: dict[int, Line]


def stamp_statement_warrants(*, grid: HarmonicGrid, excursions: dict[Fraction, Excursion]) -> HarmonicGrid:
    """Publish the certified lines' retained accidental spellings in their planned slots."""
    warrants: dict[Fraction, set[int]] = {}
    for excursion in excursions.values():
        for line in excursion.lines.values():
            for onset, _, pitch in line:
                slot = slot_at(grid=grid, onset=onset)
                scale = natural_scale_pcs(key=slot.local_key)
                pc = pitch % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 pitch class
                if pc not in scale:
                    natural = (pc - 1) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 pitch class
                    assert natural in scale, "the certified complex has a foreign pitch outside its scale forms"
                    warrants.setdefault(slot.start, set()).add(natural)
    return HarmonicGrid(tuple(replace(slot, raised_natural_pcs=slot.raised_natural_pcs | warrants[slot.start])
                              if slot.start in warrants else slot for slot in grid.slots))
