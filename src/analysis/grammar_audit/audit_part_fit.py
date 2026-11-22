"""Find an exact non-overlapping partition as far as the vocabulary permits."""
from collections import defaultdict
from collections.abc import Iterable
from typing import NamedTuple

from analysis.grammar_audit.audit_cell_fit import fitted_at
from analysis.grammar_audit.audit_types import Attack, Score


class SpanProof(NamedTuple):
    operation: str
    attacks: tuple[Attack, ...]
    dependencies: tuple[Attack, ...] = ()


class PartFit(NamedTuple):
    part: int
    attack_count: int
    proof: tuple[SpanProof, ...]
    residual: tuple[Attack, ...]


def _choices(attacks: tuple[Attack, ...], windows: Iterable[SpanProof]) -> dict[int, tuple[SpanProof, ...]]:
    positions: dict[Attack, list[int]] = defaultdict(list)
    for index, attack in enumerate(attacks):
        positions[attack].append(index)
    possible: dict[int, list[SpanProof]] = defaultdict(list)
    for proof in windows:
        if not proof.attacks:
            continue
        for start in positions.get(proof.attacks[0], ()):
            if attacks[start:start + len(proof.attacks)] == proof.attacks:
                possible[start].append(proof)
    return {start: tuple(choices) for start, choices in possible.items()}


def _fit(part: int, attacks: tuple[Attack, ...], windows: Iterable[SpanProof]) -> PartFit:
    alternatives = _choices(attacks, windows)
    count = len(attacks)
    best = [(0, 0)] * (count + 1)
    decision: list[SpanProof | None] = [None] * count
    for start in reversed(range(count)):
        best[start] = best[start + 1]
        cells = tuple(SpanProof(cell.kind, cell.render()) for cell in fitted_at(attacks, start))
        for proof in alternatives.get(start, ()) + cells:
            size = len(proof.attacks)
            assert attacks[start:start + size] == proof.attacks, "constructed cell differs from its witness"
            covered, size_cost = best[start + size]
            worth = covered + size, size_cost - 1
            if worth > best[start]:
                best[start], decision[start] = worth, proof
    residual: list[Attack] = []
    proven: list[SpanProof] = []
    start = 0
    while start < count:
        proof = decision[start]
        if proof is None:
            residual.append(attacks[start])
            start += 1
            continue
        proven.append(proof)
        start += len(proof.attacks)
    return PartFit(part, count, tuple(proven), tuple(residual))


def fit_parts(score: Score, windows: tuple[SpanProof, ...] = ()) -> tuple[PartFit, ...]:
    parts: dict[int, list[Attack]] = defaultdict(list)
    for note in score.notes:
        parts[note.attack.part].append(note.attack)
    return tuple(_fit(part, tuple(attacks), windows) for part, attacks in sorted(parts.items()))
