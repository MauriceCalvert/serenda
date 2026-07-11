"""Workflow housekeeping: trim completed.md and archive closed findings.

Two independent jobs, both idempotent, run together by main():

  1. Trim workflow/completed.md, archiving older dated blocks (below).
  2. Move every CLOSED finding (disposition != open) out of
     workflow/findings/ into workflow/findings/archive/, so the live
     finding dir holds only open (and reference) work.

Finding archiving is a PHYSICAL move only. findings_lib.FindingStore
reads workflow/findings/ AND workflow/findings/archive/, so #id
references, id-uniqueness, and blocked_by integrity are unaffected by
where a finding file lives -- validate.py and todo.py keep working
across the move. The file is renamed, never rewritten, so its bytes
(and line endings) are preserved verbatim.

--- completed.md trimming ---

completed.md is the activity log: a `# Completed` preamble followed by
dated work blocks, one per major piece of work, newest first:

  ## 2026-06-18 16:42 Harmony: minor cadences now sound their leading tone

It grows without bound. This script keeps the KEEP_RECENT most recent
*dates* live in completed.md and moves older dated blocks into
workflow/archive/completed_<YYMMDD>.md, one file per date.

Adapted from Brava's tools/cleanup.py (summary.md splitter). Two
differences for serenda:

  - completed.md is pure activity log -- every `## ` heading is a dated
    block, so there is no timeless-reference split (Brava kept static
    sections in summary.md); any non-dated `## ` heading, if one ever
    appears, is treated as preamble-adjacent and left in completed.md.
  - the archive granularity is one file PER DATE (serenda's existing
    convention, e.g. archive/completed_260321.md), not Brava's one file
    per block.

Idempotent and self-healing: on every run it reads completed.md AND all
archive/completed_*.md, de-duplicates blocks by exact content, then
rewrites the canonical layout. This consolidates the historically
overlapping / inconsistently-named slices (completed_260321.md and
completed_20260301.md both carried 2026-03-21 blocks) into one file per
date. Re-running with the same KEEP_RECENT is a no-op.

Line endings: completed.md is CRLF. Every write normalises to CRLF
(read via universal-newline, write with newline="\r\n"), so the live
file never suffers an ending flip regardless of a source file's style.

Run from anywhere; paths resolve relative to this file.
"""
from __future__ import annotations
import pathlib
import re
import sys

from findings_lib import ARCHIVE_SUBDIR, FindingStore


def _say(message: str) -> None:
    """Report a housekeeping count to stdout (L016: not print)."""
    sys.stdout.write(message + "\n")

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parent.parent  # workflow/
COMPLETED: pathlib.Path = ROOT / "completed.md"
ARCHIVE_DIR: pathlib.Path = ROOT / "archive"
ARCHIVE_GLOB: str = "completed_*.md"
FINDINGS_DIR: pathlib.Path = ROOT / "findings"
# The one-file-per-entry activity log (log.py) and where old entries retire to.
LOG_DIR: pathlib.Path = ROOT / "completed.d"
LOG_ARCHIVE: pathlib.Path = ARCHIVE_DIR / "completed.d"
NEWLINE: str = "\r\n"
HEADING_RE: re.Pattern[str] = re.compile(r"^## ", re.MULTILINE)
# A dated block is a `## ` section whose HEADING LINE contains an ISO
# date ANYWHERE -- both the modern leading form (`## 2026-06-18 16:42
# ...`) and legacy trailing forms (`## T4 -- CP-SAT Rewrite | 2026-03-16`,
# `## CS Rhythm Pre-filtering | 2026-03-16`). Searching the whole heading
# line, not just its start, is load-bearing: an earlier leading-only
# regex silently dropped 10 trailing-date archive blocks. A `## ` section
# whose heading carries no date is genuinely static reference.
DATE_RE: re.Pattern[str] = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
# How many of the most recent dates to keep live in completed.md.
KEEP_RECENT: int = 2


def extract_sections(
    text: str,
) -> tuple[str, list[str], list[tuple[str, str]]]:
    """Return (preamble, static_chunks, dated_blocks_in_source_order).

    A section is a *dated block* when its `## ` heading is date-led;
    otherwise it is a timeless *static* chunk left in completed.md.
    """
    starts: list[int] = [m.start() for m in HEADING_RE.finditer(text)]
    if not starts:
        return text, [], []
    boundaries: list[int] = starts + [len(text)]
    preamble: str = text[: starts[0]]
    static_chunks: list[str] = []
    dated_blocks: list[tuple[str, str]] = []
    for i in range(len(starts)):
        section: str = text[boundaries[i] : boundaries[i + 1]]
        heading_line: str = section.split("\n", 1)[0]
        m: re.Match[str] | None = DATE_RE.search(heading_line)
        if m:
            date: str = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
            dated_blocks.append((date, section))
        else:
            static_chunks.append(section)
    return preamble, static_chunks, dated_blocks


def _write(path: pathlib.Path, text: str) -> None:
    """Write CRLF-normalised; read via universal-newline keeps text in \n."""
    path.write_text(text, encoding="utf-8", newline=NEWLINE)


def trim_completed() -> None:
    """Merge completed.md + archive, dedupe, rewrite the canonical layout."""
    assert COMPLETED.exists(), (
        f"completed.md not found at {COMPLETED} -- run from the serenda repo "
        f"(this script resolves paths relative to workflow/tools/)."
    )
    preamble: str
    static_chunks: list[str]
    blocks_live: list[tuple[str, str]]
    preamble, static_chunks, blocks_live = extract_sections(
        COMPLETED.read_text(encoding="utf-8")
    )
    assert preamble.strip(), (
        "completed.md has no preamble before the first dated block; refusing "
        "to rewrite a file that does not look like the activity log."
    )

    blocks_archive: list[tuple[str, str]] = []
    archive_files: list[pathlib.Path] = (
        sorted(ARCHIVE_DIR.glob(ARCHIVE_GLOB)) if ARCHIVE_DIR.exists() else []
    )
    for path in archive_files:
        _, static_a, blks = extract_sections(path.read_text(encoding="utf-8"))
        # An archive holds only dated work blocks. A `## ` section here
        # with no date in its heading would be dropped by the rewrite --
        # refuse rather than lose it silently.
        assert not static_a, (
            f"{path.name}: dated-heading parse missed a `## ` block "
            f"(no date found in its heading line): "
            f"{static_a[0].splitlines()[0]!r}. Widen DATE_RE before running."
        )
        blocks_archive.extend(blks)

    # Dedupe by exact block content; live wins ties, archives in name order.
    seen: set[str] = set()
    merged: list[tuple[str, str]] = []
    for source in (blocks_live, blocks_archive):
        for date, block in source:
            if block not in seen:
                seen.add(block)
                merged.append((date, block))

    by_date: dict[str, list[str]] = {}
    for date, block in merged:
        by_date.setdefault(date, []).append(block)
    sorted_dates: list[str] = sorted(by_date.keys(), reverse=True)
    recent: list[str] = sorted_dates[:KEEP_RECENT]
    older: list[str] = sorted_dates[KEEP_RECENT:]

    # completed.md: preamble + any static chunks + the recent dates' blocks.
    live_body: str = "".join(b for d in recent for b in by_date[d])
    _write(COMPLETED, preamble + "".join(static_chunks) + live_body)

    # Archive: one file per older date. Rewrite the whole set so the
    # overlapping legacy slices collapse to the canonical per-date layout.
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    for path in archive_files:
        path.unlink()
    archive_preamble: str = preamble if preamble.strip() else "# Completed\n\n"
    for date in older:
        yymmdd: str = date[2:4] + date[5:7] + date[8:10]
        out: pathlib.Path = ARCHIVE_DIR / f"completed_{yymmdd}.md"
        _write(out, archive_preamble + "".join(by_date[date]))

    kept_blocks: int = sum(len(by_date[d]) for d in recent)
    arch_blocks: int = sum(len(by_date[d]) for d in older)
    _say(
        f"completed.md     {kept_blocks} block(s) across {len(recent)} "
        f"date(s): {', '.join(recent) or '(none)'}"
    )
    if older:
        _say(
            f"archived         {arch_blocks} block(s) across {len(older)} "
            f"date(s) -> {len(older)} file(s) (oldest {older[-1]})"
        )
    _say(f"deduped          {len(blocks_live) + len(blocks_archive) - len(merged)} "
          f"duplicate block(s) dropped")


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
    """Move completed.d/ entries older than the ``keep_recent`` most-recent dates
    into archive/completed.d/ (bytes preserved -- rename, never rewrite), keeping the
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
    """Run the housekeeping jobs: trim completed.md, archive old log entries and
    closed findings."""
    trim_completed()
    entries: int = archive_log_entries()
    _say(f"log entries      {entries} old entry file(s) archived -> archive/completed.d/")
    moved: int = archive_findings()
    _say(
        f"findings         {moved} closed finding(s) archived "
        f"-> findings/{ARCHIVE_SUBDIR}/"
    )


if __name__ == "__main__":
    main()
