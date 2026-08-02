"""Validate workflow finding files; exit non-zero on any hard violation."""
from __future__ import annotations
import graphlib
import sys
from finding_links import broken_finding_links
from findings_lib import DISPOSITIONS, Finding, FindingStore, SEVERITIES

IMPLEMENTED = "implemented"


def _cycle_errors(
    findings: list[Finding],
    present: set[int],
) -> list[str]:
    """Return a one-item list naming a dependency cycle, or empty."""
    graph = {f.id: [b for b in f.blocked_by if b in present] for f in findings}
    try:  # lawcheck: L001 graphlib reports a cycle ONLY by raising CycleError
        graphlib.TopologicalSorter(graph).prepare()
    except graphlib.CycleError as exc:
        return [f"dependency cycle: {exc.args[1]}"]
    return []


def _structural_errors(
    store: FindingStore,
    known_rules: set[str],
) -> list[str]:
    """Return all per-finding violation messages."""
    errors: list[str] = []
    for f in store.all():
        if f.disposition not in DISPOSITIONS:
            errors.append(f"#{f.id}: bad disposition {f.disposition!r}")
        if f.severity not in SEVERITIES:
            errors.append(f"#{f.id}: bad severity {f.severity!r}")
        if f.path.name.split("-", 1)[0] != f"{f.id:04d}":
            errors.append(f"#{f.id}: filename does not match id ({f.path.name})")
        for rid in f.rules:
            if rid not in known_rules:
                errors.append(f"#{f.id}: unknown rule {rid}")
        for b in f.blocked_by:
            if store.get(b) is None:
                errors.append(f"#{f.id}: blocked_by references missing finding #{b}")
        if f.disposition == IMPLEMENTED:
            if not f.has_resolution:
                errors.append(f"#{f.id}: implemented without a ## Resolution section")
            for b in f.blocked_by:
                blocker = store.get(b)
                if blocker is not None and blocker.is_open():
                    errors.append(f"#{f.id}: implemented while blocker #{b} is still open")
    return errors


def main() -> int:
    """Run every check; report violations; return 1 if any, else 0 (L016: not print)."""
    store = FindingStore()
    findings = store.all()
    present = {f.id for f in findings}
    errors = _structural_errors(store, store.spec_rule_ids())
    errors.extend(_cycle_errors(findings, present))
    errors.extend(broken_finding_links())
    if not errors:
        sys.stdout.write(f"OK: {len(findings)} findings valid\n")
        return 0
    sys.stdout.write(f"FAIL: {len(errors)} violation(s)\n")
    for msg in errors:
        sys.stdout.write(f"  - {msg}\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
