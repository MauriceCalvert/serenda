"""Keep a concrete selected construction for each reported operation."""
from typing import NamedTuple

from analysis.grammar_audit.audit_part_fit import PartFit
from analysis.grammar_audit.audit_types import Attack, Score
from analysis.grammar_audit.audit_verdicts import ScorePosition


class OperationExample(NamedTuple):
    name: str
    attacks: tuple[ScorePosition, ...]
    dependencies: tuple[ScorePosition, ...]


def _position(attack: Attack, bars: dict[Attack, int | None]) -> ScorePosition:
    return ScorePosition(bars[attack], str(attack.at), attack.part, attack.pitch)


def operation_examples(score: Score, parts: tuple[PartFit, ...]) -> tuple[OperationExample, ...]:
    bars = {note.attack: note.bar for note in score.notes}
    examples: dict[str, OperationExample] = {}
    for part in parts:
        for operation in part.proof:
            if operation.operation in examples:
                continue
            examples[operation.operation] = OperationExample(
                operation.operation,
                tuple(_position(attack, bars) for attack in operation.attacks),
                tuple(_position(attack, bars) for attack in operation.dependencies))
    return tuple(examples[name] for name in sorted(examples))
