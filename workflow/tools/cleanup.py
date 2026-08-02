"""Workflow housekeeping: archive old activity-log entries and closed findings.

Two independent jobs, both idempotent, run together by main():

  1. Move activity-log entry files older than the KEEP_RECENT most-recent dates
     out of workflow/completed/ into workflow/archive/completed/, keeping the
     live log small.
  2. Move every CLOSED finding (disposition != open) out of workflow/findings/
     into workflow/findings/archive/, so the live finding dir holds only open
     (and reference) work.

Both are PHYSICAL moves only -- the file is renamed, never rewritten, so its
bytes (and line endings) are preserved verbatim. findings_lib.FindingStore reads
workflow/findings/ AND workflow/findings/archive/, so #id references,
id-uniqueness, and blocked_by integrity are unaffected by where a finding file
lives -- validate.py and todo.py keep working across the move.

The ONE thing the move DOES break is a markdown link naming the live path:
archiving #0251 turns a doc's `findings/0251-....md` into a dead link, and
FindingStore's tolerance is precisely why nothing noticed for two sweeps.
finding_links.broken_finding_links catches exactly that, and since #0266 it is
wired into validate.py -- which pre-commit runs -- so the repoint lands in the
same commit as the archive rather than years later.

The pre-cutover monolith completed.md is retired to workflow/archive/completed.md;
there is no live single-file log to trim any more. The activity log is one file
per entry (workflow/tools/log.py); read the whole live log with completed.cmd
(workflow/tools/completed.py) and the archive directly.

Run from anywhere; paths resolve relative to this file.
"""
from __future__ import annotations
import pathlib
import sys

from findings_lib import ARCHIVE_SUBDIR, FindingStore


def _say(message: str) -> None:
    """Report a housekeeping count to stdout (L016: not print)."""
    sys.stdout.write(message + "\n")

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parent.parent  # workflow/
ARCHIVE_DIR: pathlib.Path = ROOT / "archive"
FINDINGS_DIR: pathlib.Path = ROOT / "findings"
# The one-file-per-entry activity log (log.py) and where old entries retire to.
LOG_DIR: pathlib.Path = ROOT / "completed"
LOG_ARCHIVE: pathlib.Path = ARCHIVE_DIR / "completed"
# How many of the most recent dates to keep live in the log.
KEEP_RECENT: int = 2


def archive_findings(findings_dir: pathlib.Path = FINDINGS_DIR) -> int:
    """Move every closed finding into ``findings_dir``/archive/.

    A finding is closed when its disposition is not ``open``. The file is
    renamed (bytes preserved verbatim), not rewritten. Already-archived
    findings are skipped, so re-running is a no-op. Returns the number of
    findings moved this run.
    """
    assert findings_dir.is_dir(), (
        f"findings dir not found at {findings_dir} -- run from the serenda "
        f"repo (this script resolves paths relative to workflow/tools/)."
    )
    archive_dir: pathlib.Path = findings_dir / ARCHIVE_SUBDIR
    store: FindingStore = FindingStore(findings_dir)
    moved: int = 0
    for finding in store.all():
        if finding.is_open():
            continue
        if finding.path.parent == archive_dir:
            continue
        archive_dir.mkdir(parents=True, exist_ok=True)
        dest: pathlib.Path = archive_dir / finding.path.name
        assert not dest.exists(), (
            f"{dest} already exists; refusing to overwrite. Finding "
            f"#{finding.id} is duplicated between findings/ and "
            f"findings/{ARCHIVE_SUBDIR}/ -- delete the stale copy first."
        )
        finding.path.rename(dest)
        moved += 1
    return moved


def archive_log_entries(keep_recent: int = KEEP_RECENT) -> int:
    """Move completed/ entries older than the ``keep_recent`` most-recent dates
    into archive/completed/ (bytes preserved -- rename, never rewrite), keeping the
    live log small. Entry filenames are date-led (YYYYMMDD...), so the date is the
    name prefix. Idempotent; returns the number moved."""
    if not LOG_DIR.is_dir():
        return 0
    files: list[pathlib.Path] = sorted(LOG_DIR.glob("*.md"))
    recent: set[str] = set(sorted({f.name[:8] for f in files}, reverse=True)[:keep_recent])
    moved: int = 0
    for path in files:
        if path.name[:8] in recent:
            continue
        LOG_ARCHIVE.mkdir(parents=True, exist_ok=True)
        dest: pathlib.Path = LOG_ARCHIVE / path.name
        assert not dest.exists(), f"{dest} already exists; refusing to overwrite an entry"
        path.rename(dest)
        moved += 1
    return moved


def main() -> None:
    """Run the housekeeping jobs: archive old log entries and closed findings."""
    entries: int = archive_log_entries()
    _say(f"log entries      {entries} old entry file(s) archived -> archive/completed/")
    moved: int = archive_findings()
    _say(
        f"findings         {moved} closed finding(s) archived "
        f"-> findings/{ARCHIVE_SUBDIR}/"
    )


if __name__ == "__main__":
    main()
