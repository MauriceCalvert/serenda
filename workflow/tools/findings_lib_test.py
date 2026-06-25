"""Falsifiable checks for FindingStore's dual-read (findings/ + archive/).

cleanup.py moves closed findings into findings/archive/; the store must
load BOTH locations so #id references, id-uniqueness, and blocked_by
integrity survive the move. The rejection fixture: a finding present in
both dirs (a botched move) must trip the duplicate-id assert, not be
silently de-duplicated.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from findings_lib import ARCHIVE_SUBDIR, FindingStore  # noqa: E402

FINDING: str = (
    "---\n"
    "id: {id}\n"
    "slug: demo-{id}\n"
    "severity: low\n"
    "disposition: {disp}\n"
    "scope: demo\n"
    "rules: []\n"
    "blocked_by: []\n"
    "assignee:\n"
    "---\n\n## Problem\n\nbody\n"
)


def _write(directory: Path, fid: int, disp: str = "open") -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{fid:04d}-demo-{fid}.md").write_text(
        FINDING.format(id=fid, disp=disp), encoding="utf-8"
    )


def check_loads_live_and_archive(tmp_path: Path) -> None:
    """A finding in archive/ is loaded alongside live findings."""
    _write(tmp_path, 1, "open")
    _write(tmp_path / ARCHIVE_SUBDIR, 2, "implemented")

    store = FindingStore(tmp_path)

    assert {f.id for f in store.all()} == {1, 2}
    assert store.get(2).path.parent.name == ARCHIVE_SUBDIR


def check_archive_only_dir(tmp_path: Path) -> None:
    """A live dir with everything archived still loads (empty live set)."""
    _write(tmp_path / ARCHIVE_SUBDIR, 9, "wontfix")

    store = FindingStore(tmp_path)

    assert [f.id for f in store.all()] == [9]


def check_rejects_duplicate_across_dirs(tmp_path: Path) -> None:
    """Same id in both dirs is refused, not silently merged."""
    _write(tmp_path, 3, "implemented")
    _write(tmp_path / ARCHIVE_SUBDIR, 3, "implemented")

    with pytest.raises(AssertionError):
        FindingStore(tmp_path)
