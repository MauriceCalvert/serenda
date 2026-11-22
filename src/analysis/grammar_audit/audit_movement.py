"""Audit a full score and keep verified relationships distinct from its residual."""
from collections.abc import Iterable
from contextlib import closing
from pathlib import Path
from typing import NamedTuple

from analysis.grammar_audit.audit_corpus import open_corpus, read_score
from analysis.grammar_audit.audit_types import Attack, Movement, Section
from analysis.grammar_audit.audit_manifest import Plan
from analysis.grammar_audit.audit_requirements import Requirement, inventory, source_gaps
from analysis.grammar_audit.audit_witness import Verdict, verify


class SpanResult(NamedTuple):
    title: str
    start: str
    stop: str
    attacks: int
    witnessed: int
    first_uncovered: str | None


class Result(NamedTuple):
    movement: Movement
    status: str
    attacks: int
    witnessed: int
    claims: tuple[Verdict, ...]
    spans: tuple[SpanResult, ...]
    requirements: tuple[Requirement, ...]
    source_gaps: tuple[str, ...]


def _spans(sections: tuple[Section, ...], notes: Iterable[Attack],
           evidence: frozenset[Attack]) -> tuple[SpanResult, ...]:
    attacks = tuple(notes)
    if sections:
        assert all(sections[0].start <= attack.at < sections[-1].stop for attack in attacks), (
            "a complete movement plan must delimit every attack")
    spans: list[SpanResult] = []
    for title, start, stop in sections:
        here = tuple(attack for attack in attacks if start <= attack.at < stop)
        uncovered = tuple(attack for attack in here if attack not in evidence)
        first = str(uncovered[0].at) if uncovered else None
        spans.append(SpanResult(title, str(start), str(stop), len(here), len(here) - len(uncovered), first))
    return tuple(spans)


def _status(plan: Plan | None, attacks: int, witnessed: int, claims: tuple[Verdict, ...]) -> str:
    if plan is None:
        return "unresolved"
    if any(not claim.matched for claim in claims):
        return "witness-mismatch"
    if not plan.sections:
        return "excerpt-verified"
    return "all-attacks-witnessed" if attacks == witnessed else "partially-witnessed"


def audit(path: Path, movement: Movement, plan: Plan | None) -> Result:
    with closing(open_corpus(path)) as conn:
        score = read_score(conn, movement)
    gaps = source_gaps(score)
    if plan is not None and plan.sha256.lower() != movement.sha256.lower():
        gaps += ("the preferred MIDI encoding differs from the witness's source",)
        plan = None
    claims = tuple(verify(score, claim) for claim in plan.claims) if plan is not None else ()
    evidence = frozenset(attack for claim in claims for attack in claim.evidence)
    count = sum(note.attack in evidence for note in score.notes)
    spans = _spans(plan.sections, (note.attack for note in score.notes), evidence) if plan is not None else ()
    status = _status(plan, len(score.notes), count, claims)
    return Result(movement, status, len(score.notes), count, claims, spans, inventory(score), gaps)
