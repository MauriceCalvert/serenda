"""Allow two verified melodic shapes to refer to the same sounding onset."""
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack


def _unbound_island(notes: tuple[Attack, ...], known: set[Attack]) -> tuple[tuple[Attack, ...], tuple[Attack, ...]] | None:
    missing = tuple(index for index, attack in enumerate(notes) if attack not in known)
    if not missing or len(missing) == len(notes) or missing[-1] - missing[0] + 1 != len(missing):
        return None
    start, stop = missing[0], missing[-1] + 1
    return notes[start:stop], notes[:start] + notes[stop:]


def shared_anchors(figures: tuple[SpanProof, ...], parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    known = {attack for part in parts for proof in part.proof for attack in proof.attacks}
    deductions: set[SpanProof] = set()
    result: list[SpanProof] = []
    for figure in figures:
        notes = figure.attacks
        if len(notes) < 3 or any(left.at >= right.at for left, right in zip(notes, notes[1:])):
            continue
        first, last = notes[0], notes[-1]
        choices = ((notes[1:], (first,)), (notes[:-1], (last,)), (notes[1:-1], (first, last)))
        if (island := _unbound_island(notes, known)) is not None:
            choices += (island,)
        for output, shared in choices:
            if not set(shared) <= known or set(output) <= known:
                continue
            needs: tuple[Attack, ...] = tuple(dict.fromkeys(figure.dependencies + shared))
            candidate = SpanProof("shared anchor: " + figure.operation, output, needs)
            if candidate not in deductions:
                result.append(candidate)
                deductions.add(candidate)
    return tuple(result)
