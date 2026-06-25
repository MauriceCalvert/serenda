"""Falsifiable checks for cleanup.archive_findings.

The archiver's contract: closed findings (disposition != open) move into
findings/archive/, open findings stay put, the move is byte-verbatim and
idempotent, and a finding duplicated across the two dirs is REFUSED (the
falsifiable rejection -- a checker that never rejects proves nothing).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cleanup  # noqa: E402
from findings_lib import ARCHIVE_SUBDIR, FindingStore  # noqa: E402

FINDING_TMPL: str = (
    "---\n"
    "id: {id}\n"
    "slug: {slug}\n"
    "severity: medium\n"
    "disposition: {disp}\n"
    "scope: demo\n"
    "rules: []\n"
    "blocked_by: {blocked_by}\n"
    "assignee:\n"
    "---\n\n"
    "## Problem\n\nbody for #{id}\n"
    "{resolution}"
)


def _write_finding(
    findings_dir: Path,
    fid: int,
    disp: str,
    blocked_by: str = "[]",
) -> Path:
    """Write a minimal valid finding file and return its path."""
    slug: str = f"demo-{fid}"
    resolution: str = (
        "\n## Resolution\n\nclosed\n" if disp == "implemented" else ""
    )
    path: Path = findings_dir / f"{fid:04d}-{slug}.md"
    path.write_text(
        FINDING_TMPL.format(
            id=fid, slug=slug, disp=disp, blocked_by=blocked_by,
            resolution=resolution,
        ),
        encoding="utf-8",
    )
    return path


def check_closed_move_open_stay(tmp_path: Path) -> None:
    """implemented/wontfix/superseded move; open stays in the live dir."""
    findings = tmp_path
    _write_finding(findings, 1, "open")
    _write_finding(findings, 2, "implemented")
    _write_finding(findings, 3, "wontfix")
    _write_finding(findings, 4, "superseded")

    moved: int = cleanup.archive_findings(findings)

    assert moved == 3
    archive = findings / ARCHIVE_SUBDIR
    assert (findings / "0001-demo-1.md").exists()
    assert not (findings / "0002-demo-2.md").exists()
    assert (archive / "0002-demo-2.md").exists()
    assert (archive / "0003-demo-3.md").exists()
    assert (archive / "0004-demo-4.md").exists()


def check_store_reads_across_the_move(tmp_path: Path) -> None:
    """blocked_by integrity survives: an open finding still resolves a
    blocker that has been archived (the whole reason for dual-read)."""
    findings = tmp_path
    _write_finding(findings, 10, "implemented")
    _write_finding(findings, 11, "open", blocked_by="[10]")

    cleanup.archive_findings(findings)

    store = FindingStore(findings)
    assert store.get(10) is not None  # archived but still loaded
    blocker = store.get(10)
    assert blocker.path.parent.name == ARCHIVE_SUBDIR
    # #11's blocker is closed, so it has no OPEN blockers -> it is ready.
    assert store.open_blockers(store.get(11)) == []


def check_idempotent(tmp_path: Path) -> None:
    """A second run moves nothing and leaves bytes verbatim."""
    findings = tmp_path
    p = _write_finding(findings, 5, "implemented")
    original: bytes = p.read_bytes()

    first: int = cleanup.archive_findings(findings)
    second: int = cleanup.archive_findings(findings)

    assert (first, second) == (1, 0)
    moved_bytes: bytes = (findings / ARCHIVE_SUBDIR / "0005-demo-5.md").read_bytes()
    assert moved_bytes == original  # renamed, never rewritten


def check_refuses_duplicate_across_dirs(tmp_path: Path) -> None:
    """The same finding present in BOTH dirs is the rejection fixture."""
    findings = tmp_path
    archive = findings / ARCHIVE_SUBDIR
    archive.mkdir()
    _write_finding(findings, 7, "implemented")
    # stash an identically-named copy in the archive
    (archive / "0007-demo-7.md").write_text(
        (findings / "0007-demo-7.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    # The duplicate id trips FindingStore construction first.
    with pytest.raises(AssertionError):
        cleanup.archive_findings(findings)
