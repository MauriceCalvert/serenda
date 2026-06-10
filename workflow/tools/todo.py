"""Print the finding work queue: READY, BLOCKED, and a one-line summary."""
from __future__ import annotations
from findings_lib import Finding, FindingStore

SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}
UNKNOWN_RANK = 9


def _priority(
    finding: Finding,
) -> tuple[int, int]:
    """Sort key for the ready list: severity rank then id."""
    return (SEVERITY_RANK.get(finding.severity, UNKNOWN_RANK), finding.id)


def main() -> int:
    """Compute and print the ready and blocked sections plus a summary."""
    store = FindingStore()
    findings = store.all()
    open_findings = [f for f in findings if f.is_open()]
    ready = sorted((f for f in open_findings if not store.open_blockers(f)), key=_priority)
    blocked = [f for f in open_findings if store.open_blockers(f)]
    print("READY (act on these, in priority order)")
    for f in ready:
        print(f"  [{f.severity:<6}] #{f.id} {f.slug}  ({f.scope})")
    print("  (nothing ready)" if not ready else "")
    print("BLOCKED")
    for f in blocked:
        waits = ", ".join(f"#{b}" for b in store.open_blockers(f))
        print(f"  [{f.severity:<6}] #{f.id} {f.slug}  waiting on {waits}")
    print("  (none)" if not blocked else "")
    closed = len(findings) - len(open_findings)
    print(f"summary: {len(findings)} findings, {len(ready)} ready, {len(blocked)} blocked, {closed} closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
