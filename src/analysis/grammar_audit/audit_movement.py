"""Complete a bounded movement attempt, retaining independent relationship checks."""
from contextlib import closing
from pathlib import Path
from typing import NamedTuple

from analysis.grammar_audit.analysis_examples import OperationExample, operation_examples
from analysis.grammar_audit.analysis_plan import propose
from analysis.grammar_audit.audit_corpus import open_corpus, read_score
from analysis.grammar_audit.audit_derivation import Derivation, derive
from analysis.grammar_audit.audit_manifest import Plan
from analysis.grammar_audit.audit_requirements import Requirement, inventory, source_gaps
from analysis.grammar_audit.audit_types import Attack, MetreChange, Movement, Section
from analysis.grammar_audit.audit_verdicts import GrammarGap, Outcome, classify, confirmed_gaps
from analysis.grammar_audit.audit_witness import Verdict, verify


class SpanResult(NamedTuple):
    title: str
    start: str
    stop: str
    attacks: int
    witnessed: int
    derived: int
    first_residual: Attack | None


class PartResult(NamedTuple):
    part: int
    attacks: int
    derived: int
    residual_example: tuple[Attack, ...]


class Result(NamedTuple):
    movement: Movement
    verdict: Outcome
    reason: str
    attacks: int
    witnessed: int
    derived: int
    claims: tuple[Verdict, ...]
    spans: tuple[SpanResult, ...]
    parts: tuple[PartResult, ...]
    operations: dict[str, int]
    confirmed_gaps: tuple[GrammarGap, ...]
    requirements: tuple[Requirement, ...]
    source_gaps: tuple[str, ...]
    metre: tuple[MetreChange, ...]
    examples: tuple[OperationExample, ...]


_RESIDUAL_EXAMPLE = 8


def _spans(sections: tuple[Section, ...], attacks: tuple[Attack, ...],
           evidence: frozenset[Attack], derivation: Derivation) -> tuple[SpanResult, ...]:
    if sections:
        assert all(sections[0].start <= attack.at < sections[-1].stop for attack in attacks), (
            "complete movement sections must delimit every attack")
    constructed = {attack for part in derivation.parts for step in part.proof for attack in step.attacks}
    spans: list[SpanResult] = []
    for title, start, stop in sections:
        here = tuple(attack for attack in attacks if start <= attack.at < stop)
        first = next((attack for attack in here if attack not in constructed), None)
        spans.append(SpanResult(title, str(start), str(stop), len(here),
                                sum(attack in evidence for attack in here),
                                sum(attack in constructed for attack in here), first))
    return tuple(spans)


def audit(path: Path, movement: Movement, plan: Plan | None, *, automatic: bool = False) -> Result:
    with closing(open_corpus(path)) as conn:
        score = read_score(conn, movement, with_harmony=automatic)
    source = source_gaps(score)
    stale = plan is not None and plan.sha256.lower() != movement.sha256.lower()
    if stale:
        source += ("the preferred MIDI encoding differs from the witness's source",)
        plan = None
    claims = tuple(verify(score, claim) for claim in plan.claims) if plan is not None else ()
    evidence = frozenset(attack for claim in claims for attack in claim.evidence)
    proposed = propose(score, plan, claims) if automatic else None
    derivation = proposed.derivation if proposed is not None else derive(score, plan, claims)
    attacks = tuple(note.attack for note in score.notes)
    spans = _spans(plan.sections, attacks, evidence, derivation) if plan is not None else ()
    parts = tuple(PartResult(part.part, part.attack_count, part.attack_count - len(part.residual),
                             part.residual[:_RESIDUAL_EXAMPLE]) for part in derivation.parts)
    metre = proposed.metre.changes if proposed is not None and proposed.metre is not None else ()
    gaps = confirmed_gaps(score, admitted=metre if proposed is not None else None)
    attestation = proposed.attest(score) if proposed is not None else None
    outcome, reason = classify(score, plan, claims, derivation, gaps, stale=stale, attestation=attestation)
    examples = operation_examples(score, derivation.parts) if automatic else ()
    return Result(movement, outcome, reason, len(attacks), sum(attack in evidence for attack in attacks),
                  derivation.covered, claims, spans, parts, dict(sorted(derivation.operations.items())),
                  gaps, inventory(score), source, metre, examples)
