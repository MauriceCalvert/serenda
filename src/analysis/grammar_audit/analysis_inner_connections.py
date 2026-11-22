"""Read short unassigned bridges between independently constructed notes."""
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack

_MAX_STEP = 2
_MAX_APPROACH = 12


def _choices(left: Attack, right: Attack, at: Fraction) -> tuple[SpanProof, ...]:
    if at - left.at not in SPACINGS or right.at - at not in SPACINGS:
        return ()
    distances = (-_MAX_STEP, -1, 1, _MAX_STEP)
    result: list[SpanProof] = []
    for interval in distances:
        pitch = right.pitch + interval
        approach = pitch - left.pitch
        neighbour = left.pitch == right.pitch
        passing = 0 < abs(approach) <= _MAX_STEP and approach * interval < 0
        accented = _MAX_STEP < abs(approach) <= _MAX_APPROACH and approach * interval > 0
        if neighbour or passing or accented:
            name = "returning neighbour" if neighbour else ("passing connector" if passing else "leap then step")
            result.append(SpanProof(name, (Attack(left.part, at, pitch),), (left, right)))
    for interval in distances:
        pitch = left.pitch + interval
        departure = right.pitch - pitch
        if _MAX_STEP < abs(departure) <= _MAX_APPROACH and interval * departure < 0:
            result.append(SpanProof("step then leap", (Attack(left.part, at, pitch),), (left, right)))
    for pitch in (right.pitch - OCTAVE, right.pitch + OCTAVE):
        if 0 < abs(pitch - left.pitch) <= _MAX_STEP:
            result.append(SpanProof("approach with octave transfer", (Attack(left.part, at, pitch),), (left, right)))
    return tuple(result)


def internal_connections(lines: tuple[tuple[Attack, ...], ...], parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    known = {event for part in parts for proof in part.proof for event in proof.attacks}
    result: list[SpanProof] = []
    for line in lines:
        for left, middle, right in zip(line, line[1:], line[2:]):
            if left in known and right in known and middle not in known:
                exact = tuple(proof for proof in _choices(left, right, middle.at) if proof.attacks == (middle,))
                result.extend(exact)
    return tuple(result)
