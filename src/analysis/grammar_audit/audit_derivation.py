"""Bind named source material and admit supported copies in dependency order."""
from collections import Counter, defaultdict
from typing import NamedTuple

from analysis.grammar_audit.audit_manifest import Plan
from analysis.grammar_audit.audit_part_fit import PartFit, SpanProof, fit_parts
from analysis.grammar_audit.audit_recurrent_figures import recurrent_figures
from analysis.grammar_audit.audit_types import Attack, Score, Verdict


class Derivation(NamedTuple):
    parts: tuple[PartFit, ...]
    operations: Counter[str]

    @property
    def covered(self) -> int:
        return sum(part.attack_count - len(part.residual) for part in self.parts)

    @property
    def first_residual(self) -> Attack | None:
        return min((part.residual[0] for part in self.parts if part.residual),
                   key=lambda attack: (attack.at, attack.part, attack.pitch), default=None)


def _covered(parts: tuple[PartFit, ...]) -> frozenset[Attack]:
    return frozenset(attack for part in parts for step in part.proof for attack in step.attacks)


def _seeds(score: Score, plan: Plan) -> tuple[SpanProof, ...]:
    seeds = tuple(SpanProof("material:" + material.name,
                            tuple(note.attack for note in score.notes if material.window.contains(note.attack)))
                  for material in plan.material)
    assert all(seed.attacks for seed in seeds), "a declared material window contains no attacks"
    return seeds


def _cadences(witnesses: tuple[Verdict, ...]) -> tuple[SpanProof, ...]:
    parts: dict[tuple[str, int], list[Attack]] = defaultdict(list)
    for witness in witnesses:
        if witness.matched and not witness.source:
            for attack in witness.target:
                parts[(witness.name, attack.part)].append(attack)
    return tuple(SpanProof("cadence:" + name, tuple(sorted(events, key=lambda item: (item.at, item.pitch))))
                 for (name, _part), events in parts.items())


def _fit_declared(score: Score, plan: Plan, witnesses: tuple[Verdict, ...],
                  mined: tuple[SpanProof, ...]) -> tuple[PartFit, ...]:
    seeds = _seeds(score, plan) + _cadences(witnesses) + mined
    parts = fit_parts(score, seeds)
    admitted: list[Verdict] = []
    pending = tuple(witness for witness in witnesses if
                    witness.matched and witness.source and witness.target and
                    witness.source[0].at < witness.target[0].at)
    possible = _covered(parts)
    while pending:
        new = tuple(witness for witness in pending if set(witness.source) <= possible)
        if not new:
            break
        pending = tuple(witness for witness in pending if witness not in new)
        admitted.extend(new)
        possible = possible.union(attack for witness in new for attack in witness.target)
    while admitted:
        windows = tuple(SpanProof("reuse:" + witness.name, witness.target) for witness in admitted)
        parts = fit_parts(score, seeds + windows)
        kept = _covered(parts)
        remaining = [witness for witness in admitted if set(witness.source) <= kept]
        if len(remaining) == len(admitted):
            return parts
        admitted = remaining
    return fit_parts(score, seeds)


def derive_from(score: Score, plan: Plan | None, witnesses: tuple[Verdict, ...],
                candidates: tuple[SpanProof, ...]) -> Derivation:
    parts = (_fit_declared(score, plan, witnesses, candidates)
             if plan and plan.sections else fit_parts(score, candidates))
    operations = Counter(step.operation for part in parts for step in part.proof)
    return Derivation(parts, operations)


def derive(score: Score, plan: Plan | None, witnesses: tuple[Verdict, ...]) -> Derivation:
    return derive_from(score, plan, witnesses, recurrent_figures(score))
