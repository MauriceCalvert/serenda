"""Machine-readable results and a concise movement audit summary."""
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import TypedDict

from analysis.grammar_audit.audit_cells import MAX_CELL_ATTACKS, MIN_CELL_ATTACKS
from analysis.grammar_audit.audit_movement import Result
from analysis.grammar_audit.audit_recurrent_figures import MIN_REUSE_ATTACKS
from analysis.grammar_audit.audit_requirements import Requirement
from analysis.grammar_audit.audit_types import Attack
from analysis.grammar_audit.audit_verdicts import GrammarGap, OUTCOMES


def label(result: Result) -> str:
    return f"{result.movement.catalog} {result.movement.number}/{result.movement.ordinal}"


def _example(result: Result, requirement: Requirement) -> str:
    bar = f", bar {requirement.bar}" if requirement.bar is not None else ""
    return f"{label(result)}{bar}, offset {requirement.at}: {requirement.detail}"


def _profile(automatic: bool) -> str:
    return "local-metre-automatic-v2" if automatic else "fixed-metre-v1"


class RequirementSummary(TypedDict):
    movements: int
    examples: list[str]


def grouped(results: Iterable[Result]) -> dict[str, RequirementSummary]:
    counts: Counter[str] = Counter()
    examples: dict[str, list[str]] = defaultdict(list)
    for result in results:
        for requirement in result.requirements:
            counts[requirement.code] += 1
            bucket = examples[requirement.code]
            if len(bucket) < 3:
                bucket.append(_example(result, requirement))
    return {name: {"movements": count, "examples": examples[name]}
            for name, count in sorted(counts.items())}


def _attack(attack: Attack | None) -> dict[str, int | str] | None:
    if attack is None:
        return None
    return {"part": attack.part, "at": str(attack.at), "pitch": attack.pitch}


def _gap(gap: GrammarGap) -> dict[str, object]:
    return {**gap._asdict(), "before_attack": gap.before_attack._asdict(),
            "after_attack": gap.after_attack._asdict()}


def _movement(result: Result) -> dict[str, object]:
    return {"movement": result.movement._asdict(), "verdict": result.verdict, "reason": result.reason,
            "attacks": result.attacks, "witnessed": result.witnessed, "derived": result.derived,
            "claims": [{"id": claim.name, "matched": claim.matched, "detail": claim.detail,
                        "source_insufficient": claim.source_insufficient} for claim in result.claims],
            "spans": [{**span._asdict(), "first_residual": _attack(span.first_residual)} for span in result.spans],
            "parts": [{**part._asdict(), "residual_example": [_attack(attack) for attack in part.residual_example]}
                      for part in result.parts],
            "operations": result.operations, "confirmed_gaps": [_gap(gap) for gap in result.confirmed_gaps],
            "operation_examples": [{"name": entry.name,
                                    "attacks": [attack._asdict() for attack in entry.attacks],
                                    "dependencies": [attack._asdict() for attack in entry.dependencies]}
                                   for entry in result.examples],
            "requirements": [item._asdict() for item in result.requirements], "source_gaps": result.source_gaps,
            "metre": [{"at": str(event.at), "signature": [event.numerator, event.denominator]}
                      for event in result.metre]}


def _counts(results: tuple[Result, ...]) -> dict[str, int]:
    counts = Counter(result.verdict for result in results)
    return {outcome: counts[outcome] for outcome in OUTCOMES}


def document(results: tuple[Result, ...], *, automatic: bool = False) -> dict[str, object]:
    return {"profile": _profile(automatic), "cell_attack_bounds": [MIN_CELL_ATTACKS, MAX_CELL_ATTACKS],
            "reuse_attack_bounds": [MIN_REUSE_ATTACKS, MAX_CELL_ATTACKS],
            "verdicts": _counts(results), "requirements": grouped(results),
            "movements": [_movement(result) for result in results]}


def _details(result: Result, show_spans: bool) -> list[str]:
    lines = []
    if result.claims or show_spans:
        lines.append(f"{label(result)}: {result.verdict}; {result.derived}/{result.attacks} derived, "
                     f"{result.witnessed}/{result.attacks} witnessed")
    for claim in result.claims:
        if show_spans or not claim.matched:
            status = "source insufficient" if claim.source_insufficient else ("pass" if claim.matched else "FAIL")
            lines.append(f"  {status} {claim.name}: {claim.detail}")
    if show_spans:
        for span in result.spans:
            lines.append(f"  {span.title} [{span.start}, {span.stop}): {span.derived}/{span.attacks} derived, "
                         f"{span.witnessed} witnessed, first residual {_attack(span.first_residual)}")
        for gap in result.confirmed_gaps:
            lines.append(f"  {gap.requirement} at {gap.at}: {gap.before_signature} -> {gap.after_signature}; "
                         f"earlier attack {gap.before_attack}, later attack {gap.after_attack}")
    return lines


def summary(results: tuple[Result, ...], *, show_spans: bool, automatic: bool = False) -> str:
    lines = [f"Audited {len(results)} movements against {_profile(automatic)}"]
    lines.extend(f"  {name}: {count}" for name, count in _counts(results).items())
    lines.append("Other observed requirements")
    for name, row in grouped(results).items():
        lines.append(f"  {name}: {row['movements']} movements")
        lines.extend(f"    {entry}" for entry in row["examples"])
    for result in results:
        lines.extend(_details(result, show_spans))
    return "\n".join(lines)
