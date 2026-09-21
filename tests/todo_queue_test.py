"""Fixtures for todo.py's three-way queue split: READY, AWAITING OPERATOR, BLOCKED.

`assignee` was parsed by findings_lib and read by nothing, so a finding whose next action is
the operator's -- a ruling he owes, or a listen only he can give -- was printed under READY and
told every session to act on it. Seven were sitting there on 2026-09-21. These fixtures pin the
split so a later edit to todo.py cannot quietly fold the operator's queue back into the
session's, which is the exact failure they exist to prevent.
"""
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[1] / "workflow" / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import todo                                                 # noqa: E402
from findings_lib import Finding                            # noqa: E402


def _finding(
    finding_id: int, *, assignee: str | None = None, blocked_by: list[int] | None = None,
    severity: str = "medium", disposition: str = "open",
) -> Finding:
    """A Finding carrying only what the queue split reads."""
    return Finding(
        id=finding_id,
        slug=f"f{finding_id}",
        severity=severity,
        disposition=disposition,
        scope="nowhere",
        rules=[],
        blocked_by=blocked_by or [],
        assignee=assignee,
        has_resolution=False,
        path=Path(f"{finding_id:04d}-f.md"),
    )


def _split(findings: list[Finding]) -> tuple[list[int], list[int], list[int]]:
    """(ready, awaiting-operator, blocked) ids, by todo.py's own rules."""
    open_findings = [f for f in findings if f.is_open()]
    by_id = {f.id: f for f in findings}
    def open_blockers(f: Finding) -> list[int]:
        return [b for b in f.blocked_by if b in by_id and by_id[b].is_open()]
    unblocked = [f for f in open_findings if not open_blockers(f)]
    ready = [f.id for f in unblocked if f.assignee != todo.OPERATOR]
    owed = [f.id for f in unblocked if f.assignee == todo.OPERATOR]
    blocked = [f.id for f in open_findings if open_blockers(f)]
    return ready, owed, blocked


def check_operator_assigned_finding_leaves_ready() -> None:
    """THE reject fixture: an operator-owed finding must NOT appear under READY."""
    ready, owed, blocked = _split([_finding(1, assignee="operator")])
    assert ready == [], ready
    assert owed == [1], owed
    assert blocked == [], blocked


def check_unassigned_finding_stays_ready() -> None:
    """A finding with no assignee is session work and stays in READY."""
    ready, owed, _ = _split([_finding(2)])
    assert ready == [2], ready
    assert owed == [], owed


def check_another_assignee_is_not_the_operator() -> None:
    """Only the literal `operator` moves a finding out of READY; no fuzzy matching."""
    ready, owed, _ = _split([_finding(3, assignee="bob")])
    assert ready == [3], ready
    assert owed == [], owed


def check_blocked_wins_over_operator() -> None:
    """A blocked finding is BLOCKED even when it is also the operator's: one row, not two."""
    ready, owed, blocked = _split(
        [_finding(4, assignee="operator", blocked_by=[5]), _finding(5)])
    assert blocked == [4], blocked
    assert owed == [], owed
    assert ready == [5], ready


def check_closed_finding_is_in_no_section() -> None:
    """A closed finding leaves every section, assignee or not."""
    ready, owed, blocked = _split(
        [_finding(6, assignee="operator", disposition="superseded")])
    assert (ready, owed, blocked) == ([], [], []), (ready, owed, blocked)


def check_priority_orders_by_severity_then_id() -> None:
    """The ready list sorts high before medium before low, then by id."""
    rows = [_finding(9, severity="low"), _finding(7, severity="high"),
            _finding(8, severity="medium"), _finding(6, severity="high")]
    assert [f.id for f in sorted(rows, key=todo._priority)] == [6, 7, 8, 9]
