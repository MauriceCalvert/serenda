"""Shared git add-date helper for the not-retroactive checkers (M006, M008; A007).

A file is "new" if its git add-date is strictly after the cutoff (2026-06-29);
files added on or before the cutoff are grandfathered. The add-date is the author
date of the commit that first added the CONTENT, followed across renames:

    git log --follow --diff-filter=A --format=%aI -- <path>

``--follow`` is load-bearing, not a nicety. Without it the query reports when the
*path* first appeared, so `git mv` restamps a file as brand new and silently strips
the grandfathering M006/M008 grant it by date -- a pure relocation would re-arm the
size cap over the whole moved tree. M006's own text ("not retroactive; existing
duplicates are grandfathered") is about when a file was AUTHORED, and moving a file
does not author it. ``--follow`` needs exactly one pathspec, which is what we pass.

FAIL-OPEN: if git is unavailable, the path is untracked, or no date is returned,
the file is treated as EXEMPT (grandfathered), never flagged. We never fail closed
on a file whose provenance we cannot establish -- a missing date must not block a
commit. subprocess is the sanctioned IO seam here (a CLI lint tool, not the
deterministic composition core), so no try/except is needed: a non-zero git exit
yields empty stdout, which we read as "no date" -> exempt.

Test seam: SERENDA_LAWCHECK_NEW (a path-substring allowlist, separator ';') forces
is_new True for matching paths, so the M006/M008 falsifiability fixtures exercise the
post-cutoff branch deterministically without a future git date. Production is pure git.
"""
import os
import subprocess
from pathlib import Path

CUTOFF = "2026-06-29"
_GIT = "git"
_NEW_ENV = "SERENDA_LAWCHECK_NEW"


def _forced_new(*, path: str) -> bool:
    raw = os.environ.get(_NEW_ENV, "")
    return any(frag and frag in path for frag in raw.split(";"))


def add_date(*, path: str) -> str | None:
    """Return the ISO add-date (date portion) of path, or None if unknown/exempt.

    The pathspec is the file's ABSOLUTE path and git is anchored at the file's own
    directory (always inside the repo), so the add-date query is correct whatever
    the caller's cwd or the form of *path* (absolute, repo-root-relative, or
    nested-relative). The earlier code passed *path* verbatim as the pathspec while
    anchored in a subdirectory: a repo-root-relative path then matched nothing, and
    the empty result fell open -- silently grandfathering a file that should have
    been size-checked (finding #0127 secondary sub-item, masking manual
    lawcheck_run.py pre-checks).

    Rename-following is on (see the module docstring): the date is the content's
    first appearance, not the current path's. The LAST line is taken because
    ``git log`` prints newest first, so the earliest add is at the end.
    """
    target = Path(path).resolve()
    result = subprocess.run(
        args=[_GIT, "-C", str(target.parent), "log", "--follow", "--diff-filter=A",
              "--format=%aI", "--", str(target)],
        capture_output=True, text=True, check=False,
    )
    first = result.stdout.strip().splitlines()
    if not first:
        return None
    return first[-1].strip()[:10]


def is_new(*, path: str) -> bool:
    """True only when path's add-date is strictly after CUTOFF (fail-open: unknown -> False)."""
    if _forced_new(path=path):
        return True
    date = add_date(path=path)
    if date is None:
        return False
    return date > CUTOFF
