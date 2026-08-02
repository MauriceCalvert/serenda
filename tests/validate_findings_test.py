"""Reject fixtures for validate.py's dependency-cycle check (E007).

`_cycle_errors` guarded the finding queue with no test that ever constructed a
cycle -- named as a gap in #0266, since a rewrite of it (one of the options that
finding weighed) would have been unverified against the single case it exists
for. The L001 relaxation kept the graphlib route, so these fixtures pin the
behaviour that survived.
"""
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[1] / "workflow" / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

import validate                                             # noqa: E402
from findings_lib import Finding                            # noqa: E402


def _finding(finding_id: int, blocked_by: list[int]) -> Finding:
    """A Finding carrying only what the cycle check reads."""
    return Finding(
        id=finding_id,
        slug=f"f{finding_id}",
        severity="low",
        disposition="open",
        scope="nowhere",
        rules=[],
        blocked_by=blocked_by,
        assignee=None,
        has_resolution=False,
        path=Path(f"{finding_id:04d}-f.md"),
    )


def check_two_finding_cycle_is_rejected() -> None:
    """THE reject fixture: A blocks B and B blocks A."""
    findings = [_finding(1, [2]), _finding(2, [1])]
    errors = validate._cycle_errors(findings, {1, 2})
    assert len(errors) == 1, errors
    assert "dependency cycle" in errors[0], errors[0]


def check_three_finding_cycle_is_rejected() -> None:
    """A longer ring, so the check is not a two-node special case."""
    findings = [_finding(1, [2]), _finding(2, [3]), _finding(3, [1])]
    errors = validate._cycle_errors(findings, {1, 2, 3})
    assert len(errors) == 1, errors


def check_self_blocking_finding_is_rejected() -> None:
    """The degenerate ring: a finding that blocks itself."""
    findings = [_finding(1, [1])]
    assert len(validate._cycle_errors(findings, {1})) == 1


def check_acyclic_chain_is_accepted() -> None:
    """The no-op direction -- a check that rejects every graph proves nothing."""
    findings = [_finding(1, [2]), _finding(2, [3]), _finding(3, [])]
    assert validate._cycle_errors(findings, {1, 2, 3}) == []


def check_blocker_outside_the_set_is_ignored() -> None:
    """A blocked_by naming an absent finding is referential integrity's job
    (_structural_errors), not the cycle check's -- it must not crash here."""
    findings = [_finding(1, [999])]
    assert validate._cycle_errors(findings, {1}) == []
