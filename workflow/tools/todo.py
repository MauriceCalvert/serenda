"""Print the finding work queue: READY, AWAITING OPERATOR, BLOCKED, and a one-line summary."""
from __future__ import annotations
from findings_lib import Finding, FindingStore

SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}
UNKNOWN_RANK = 9
# A finding whose NEXT action is the operator's -- a ruling he owes, or a listen only he can
# give -- is not work a session can pick up, and listing it under READY tells every session to
# act on something it cannot. `assignee` is the schema's own field (workflow/README.md); it was
# parsed by findings_lib and read by nothing until this split.
OPERATOR = "operator"


def _priority(
    finding: Finding,
) -> tuple[int, int]:
    """Sort key for a queue section: severity rank then id."""
    return (SEVERITY_RANK.get(finding.severity, UNKNOWN_RANK), finding.id)


def _section(title: str, findings: list[Finding], empty: str) -> None:
    """Print one queue section, or its empty marker (L016: a report CLI's own stdout)."""
    print(title)
    for f in findings:
        print(f"  [{f.severity:<6}] #{f.id} {f.slug}  ({f.scope})")
    if not findings:
        print(f"  ({empty})")


def main() -> int:
    """Compute and print the ready, operator-owed and blocked sections plus a summary."""
    store = FindingStore()
    findings = store.all()
    open_findings = [f for f in findings if f.is_open()]
    unblocked = [f for f in open_findings if not store.open_blockers(f)]
    ready = sorted((f for f in unblocked if f.assignee != OPERATOR), key=_priority)
    owed = sorted((f for f in unblocked if f.assignee == OPERATOR), key=_priority)
    blocked = [f for f in open_findings if store.open_blockers(f)]
    _section("READY (act on these, in priority order)", ready, "nothing ready")
    _section("AWAITING OPERATOR (his ruling or his ear -- not session work)", owed, "none")
    print("BLOCKED")
    for f in blocked:
        waits = ", ".join(f"#{b}" for b in store.open_blockers(f))
        print(f"  [{f.severity:<6}] #{f.id} {f.slug}  waiting on {waits}")
    print("  (none)" if not blocked else "")
    closed = len(findings) - len(open_findings)
    print(f"summary: {len(findings)} findings, {len(ready)} ready, {len(owed)} awaiting operator, "
          f"{len(blocked)} blocked, {closed} closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
