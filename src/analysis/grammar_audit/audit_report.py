"""Summarise validated spans and first evidence for each observed requirement."""
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import TypedDict

from analysis.grammar_audit.audit_movement import Result
from analysis.grammar_audit.audit_requirements import Requirement


def label(result: Result) -> str:
    return f"{result.movement.catalog} {result.movement.number}/{result.movement.ordinal}"


def _example(result: Result, requirement: Requirement) -> str:
    bar = f", bar {requirement.bar}" if requirement.bar is not None else ""
    return f"{label(result)}{bar}, offset {requirement.at}: {requirement.detail}"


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


def document(results: tuple[Result, ...]) -> dict[str, object]:
    return {
        "status": dict(sorted(Counter(result.status for result in results).items())),
        "requirements": grouped(results),
        "movements": [
            {"movement": result.movement._asdict(), "status": result.status,
             "attacks": result.attacks, "witnessed": result.witnessed,
             "claims": [{"id": claim.name, "matched": claim.matched, "detail": claim.detail}
                        for claim in result.claims],
             "spans": [span._asdict() for span in result.spans],
             "requirements": [item._asdict() for item in result.requirements],
             "source_gaps": result.source_gaps}
            for result in results],
    }


def summary(results: tuple[Result, ...], *, show_spans: bool) -> str:
    statuses = Counter(result.status for result in results)
    lines = [f"Audited {len(results)} movements"]
    lines.extend(f"  {name}: {count}" for name, count in sorted(statuses.items()))
    source_gaps = sum(bool(result.source_gaps) for result in results)
    lines.append(f"  source evidence limitations: {source_gaps} movements")
    lines.append("Observed requirements beyond the witness vocabulary")
    for name, row in grouped(results).items():
        lines.append(f"  {name}: {row['movements']} movements")
        lines.extend(f"    {entry}" for entry in row["examples"])
    for result in results:
        if result.claims or show_spans:
            lines.append(f"{label(result)}: {result.status}; {result.witnessed}/{result.attacks} attacks in verified claims")
        for claim in result.claims:
            if show_spans or not claim.matched:
                status = "pass" if claim.matched else "FAIL"
                lines.append(f"  {status} {claim.name}: {claim.detail}")
        if show_spans:
            lines.extend(f"  {span.title} [{span.start}, {span.stop}): {span.witnessed}/{span.attacks}; "
                         f"first uncovered {span.first_uncovered or '-'}" for span in result.spans)
    return "\n".join(lines)
