"""Shared git add-date helper for the not-retroactive checkers (M006, M008; A007).

A file is "new" if its git add-date is strictly after the cutoff (2026-06-29);
files added on or before the cutoff are grandfathered. The add-date is the author
date of the commit that first added the path:

    git log --diff-filter=A --format=%aI -- <path>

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
    """Return the ISO add-date (date portion) of path, or None if unknown/exempt."""
    repo = str(Path(path).resolve().parent)
    result = subprocess.run(
        args=[_GIT, "-C", repo, "log", "--diff-filter=A", "--format=%aI", "--", path],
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
