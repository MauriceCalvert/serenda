"""Generate small independent cells from a finite, named pitch vocabulary."""
from fractions import Fraction
from itertools import cycle
from typing import NamedTuple

from analysis.grammar_audit.audit_types import Attack
from common.constants_piece import PIECE_OCTAVE_SEMITONES

OCTAVE = PIECE_OCTAVE_SEMITONES
MIN_CELL_ATTACKS = 4
MAX_CELL_ATTACKS = 16
_MAJOR = (0, 2, 4, 5, 7, 9, 11)
_TRIADS = ((0, 3, 6), (0, 3, 7), (0, 4, 7), (0, 4, 8))


class Cell(NamedTuple):
    kind: str
    origin: Attack
    step: Fraction
    count: int
    direction: int = 0
    pc_set: frozenset[int] = frozenset()
    neighbour: int | None = None

    def render(self) -> tuple[Attack, ...]:
        if self.neighbour is not None:
            alternating = cycle((self.origin.pitch, self.neighbour))
            return tuple(Attack(self.origin.part, self.origin.at + index * self.step, next(alternating))
                         for index in range(self.count))
        pitch = self.origin.pitch
        rendered: list[Attack] = []
        for index in range(self.count):
            rendered.append(Attack(self.origin.part, self.origin.at + index * self.step, pitch))
            if self.pc_set:
                pitch = next(pitch + self.direction * jump for jump in range(1, OCTAVE)
                             if (pitch + self.direction * jump) % OCTAVE in self.pc_set)
        return tuple(rendered)


def _profiles(shapes: tuple[tuple[int, ...], ...]) -> tuple[frozenset[int], ...]:
    return tuple(sorted({frozenset((root + pc) % OCTAVE for pc in shape)
                         for shape in shapes for root in range(OCTAVE)}, key=lambda pcs: tuple(sorted(pcs))))


SCALES = _profiles((_MAJOR,))
TRIADS = _profiles(_TRIADS)
