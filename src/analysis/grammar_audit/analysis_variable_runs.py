"""Derive scalar contours that change their attack rate once."""
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.audit_cells import Cell, MAX_CELL_ATTACKS, MIN_CELL_ATTACKS, OCTAVE, SCALES
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack

_STEP_INTERVALS = (1, 2)
_RATE_RATIOS = (Fraction(1, 2), Fraction(2))


class VariableRun(NamedTuple):
    contour: Cell
    pivot: int
    later_step: Fraction

    def render(self) -> tuple[Attack, ...]:
        start, step = self.contour.origin.at, self.contour.step
        pitches = (attack.pitch for attack in self.contour.render())
        return tuple(Attack(self.contour.origin.part,
                            start + min(i, self.pivot) * step + max(i - self.pivot, 0) * self.later_step,
                            pitch) for i, pitch in enumerate(pitches))


def _candidate(window: tuple[Attack, ...]) -> VariableRun | None:
    first, second = window[:2]
    origin_step = second.at - first.at
    if origin_step <= 0:
        return None
    direction = 1 if second.pitch > first.pitch else -1
    if any(direction * (b.pitch - a.pitch) not in _STEP_INTERVALS for a, b in zip(window, window[1:])):
        return None
    gaps = tuple(b.at - a.at for a, b in zip(window, window[1:]))
    pivot = next((i for i, gap in enumerate(gaps) if gap != origin_step), len(gaps))
    if pivot == len(gaps) or gaps[pivot] / origin_step not in _RATE_RATIOS:
        return None
    later = gaps[pivot]
    if any(gap != later for gap in gaps[pivot:]):
        return None
    pitches = {attack.pitch % OCTAVE for attack in window}
    scale = next((pc_set for pc_set in SCALES if pitches <= pc_set), None)
    if scale is None:
        return None
    return VariableRun(Cell("variable scalar run", first, origin_step, len(window), direction, scale), pivot, later)


def variable_runs(line: tuple[Attack, ...]) -> tuple[SpanProof, ...]:
    proofs: list[SpanProof] = []
    for start in range(len(line)):
        available = line[start:start + MAX_CELL_ATTACKS]
        for size in range(MIN_CELL_ATTACKS, len(available) + 1):
            window = available[:size]
            run = _candidate(window)
            if run is None:
                continue
            actual = run.render()
            if actual == window:
                proofs.append(SpanProof("variable scalar run", actual))
    return tuple(proofs)
