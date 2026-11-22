"""Recognize a compact return to an anchor via its upper or lower neighbour."""
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack

_MAX_EXTENT = Fraction(1, 4)
_NEIGHBOUR_STEPS = (-2, -1, 1, 2)


def ornaments(line: tuple[Attack, ...]) -> tuple[SpanProof, ...]:
    figures: list[SpanProof] = []
    for start, turn, finish in zip(line, line[1:], line[2:]):
        first, second = turn.at - start.at, finish.at - turn.at
        if first not in SPACINGS or second not in SPACINGS or first + second > _MAX_EXTENT:
            continue
        for shift in _NEIGHBOUR_STEPS:
            notes = (start,
                     Attack(start.part, start.at + first, start.pitch + shift),
                     Attack(start.part, start.at + first + second, start.pitch))
            if notes == (start, turn, finish):
                figures.append(SpanProof("three-attack neighbour ornament", notes))
    return tuple(figures)
