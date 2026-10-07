"""Validate workflow finding files, and that nothing under the scratch output/ is tracked; exit non-zero on any hard violation."""
from __future__ import annotations
import graphlib
import sys
from finding_links import broken_finding_links
from findings_lib import ARCHIVE_SUBDIR, DISPOSITIONS, Finding, FindingStore, SEVERITIES
from tracked_output import tracked_output_errors, tracked_paths

IMPLEMENTED = "implemented"
# workflow/README.md: cleanup.py moves every CLOSED finding out of findings/ "so the live
# finding dir holds only open (and reference) work". That invariant had no check, and
# nothing calls cleanup.py -- so between 2026-09-16 and 2026-09-21 it went unrun and 34
# closed findings accumulated in the live directory, making the queue read 102 where the
# open work was 68. Checked here because this is what the pre-commit hook runs.
_ARCHIVE_FIX = "run: .venv/Scripts/python.exe workflow/tools/cleanup.py"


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


def _unarchived_errors(store: FindingStore) -> list[str]:
    """A CLOSED finding still sitting in the live findings dir. One message per finding, each
    naming the one command that fixes every one of them."""
    return [
        f"#{f.id}: {f.disposition} but still in findings/ -- {_ARCHIVE_FIX}"
        for f in store.all()
        if not f.is_open() and f.path.parent.name != ARCHIVE_SUBDIR
    ]


def main() -> int:
    """Run every check; report violations; return 1 if any, else 0 (L016: not print)."""
    store = FindingStore()
    findings = store.all()
    present = {f.id for f in findings}
    errors = _structural_errors(store, store.spec_rule_ids())
    errors.extend(_cycle_errors(findings, present))
    errors.extend(_unarchived_errors(store))
    errors.extend(broken_finding_links())
    errors.extend(tracked_output_errors(tracked_paths()))
    if not errors:
        sys.stdout.write(f"OK: {len(findings)} findings valid\n")
        return 0
    sys.stdout.write(f"FAIL: {len(errors)} violation(s)\n")
    for msg in errors:
        sys.stdout.write(f"  - {msg}\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
