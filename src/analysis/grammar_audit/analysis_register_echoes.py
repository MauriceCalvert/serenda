"""Infer a register transfer from a preceding or simultaneous octave of a tone."""
from collections import defaultdict
from itertools import groupby

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof
from analysis.grammar_audit.audit_types import Attack, Score


def octave_echoes(score: Score, parts: tuple[PartFit, ...]) -> tuple[SpanProof, ...]:
    bound = {attack for part in parts for proof in part.proof for attack in proof.attacks}
    last: dict[int, tuple[Attack, ...]] = {}
    result: list[SpanProof] = []
    for at, group in groupby(score.notes, key=lambda note: note.attack.at):
        current: dict[int, list[Attack]] = defaultdict(list)
        for note in group:
            current[note.attack.part].append(note.attack)
        for part, attacks in current.items():
            previous = tuple(event for event in last.get(part, ()) if at - event.at in SPACINGS)
            anchors = previous + tuple(event for events in current.values() for event in events
                                       if event.part != part)
            if len(attacks) == 1 and attacks[0] not in bound:
                for anchor in anchors:
                    if anchor in bound and abs(attacks[0].pitch - anchor.pitch) == OCTAVE:
                        transposed = anchor.pitch + (OCTAVE if attacks[0].pitch > anchor.pitch else -OCTAVE)
                        result.append(SpanProof("octave register transfer", (Attack(part, at, transposed),), (anchor,)))
                        break
            last[part] = tuple(attacks)
    return tuple(result)
