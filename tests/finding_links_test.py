"""Reject fixtures for the finding-link checker (E007: a validator that has
never failed proves nothing).

The first fixture is the real defect: workflow/baselines/README.md linked to
#0023 and #0026 by their live path, an earlier cleanup.py sweep archived both,
and the dead links sat unnoticed until the 2026-08-02 sweep went looking.
"""
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[1] / "workflow" / "tools"
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

from finding_links import broken_finding_links                # noqa: E402

_FINDING_BODY = """---
id: 0023
slug: a-finding
severity: low
disposition: wontfix
scope: nowhere
rules: []
blocked_by: []
---

# A finding
"""


def _repo(root: Path, *, archived: bool) -> Path:
    """Build a miniature repo whose one finding is live or archived."""
    findings = root / "workflow" / "findings"
    target = findings / "archive" if archived else findings
    target.mkdir(parents=True, exist_ok=True)
    (target / "0023-a-finding.md").write_text(_FINDING_BODY, encoding="utf-8")
    return root


def check_archived_finding_is_rejected(tmp_path: Path) -> None:
    """THE reject fixture: a link to a finding cleanup.py has archived."""
    root = _repo(tmp_path, archived=True)
    (root / "doc.md").write_text(
        "see [#0023](workflow/findings/0023-a-finding.md)", encoding="utf-8"
    )
    errors = broken_finding_links(root)
    assert len(errors) == 1, errors
    assert "dead finding link" in errors[0]
    # The message must point at the archive, or it does not help anyone fix it.
    assert "workflow/findings/archive/0023-a-finding.md" in errors[0], errors[0]


def check_live_finding_is_accepted(tmp_path: Path) -> None:
    """The no-op direction: a checker that rejects everything proves nothing."""
    root = _repo(tmp_path, archived=False)
    (root / "doc.md").write_text(
        "see [#0023](workflow/findings/0023-a-finding.md)", encoding="utf-8"
    )
    assert broken_finding_links(root) == []


def check_relative_link_resolves_from_its_own_directory(tmp_path: Path) -> None:
    """A link resolves against the linking file's dir, as a renderer resolves it."""
    root = _repo(tmp_path, archived=False)
    nested = root / "docs" / "Tier3_Design"
    nested.mkdir(parents=True)
    (nested / "plan.md").write_text(
        "see [#0023](../../workflow/findings/0023-a-finding.md)", encoding="utf-8"
    )
    assert broken_finding_links(root) == []


def check_missing_finding_says_so(tmp_path: Path) -> None:
    """A link to a finding that exists nowhere must not claim a location."""
    root = _repo(tmp_path, archived=False)
    (root / "doc.md").write_text(
        "see [#9999](workflow/findings/9999-ghost.md)", encoding="utf-8"
    )
    errors = broken_finding_links(root)
    assert len(errors) == 1, errors
    assert "exists under workflow/findings/ at all" in errors[0], errors[0]
