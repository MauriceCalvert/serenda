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

NO ADD-DATE, TWO CASES (finding #0279). ``git log --diff-filter=A`` sees only committed
history, so an uncommitted module -- untracked or merely staged -- has no add-date and
add_date returns None. That None is AMBIGUOUS, and is_new splits it rather than blanket-
grandfathering as the earlier code did:

  - GENUINELY UNKNOWN provenance -- git unavailable, HEAD unresolvable, or a path already
    in HEAD's tree that a shallow clone left dateless -- FAILS OPEN: not new, grandfathered.
    A file whose age we cannot establish must never fail closed and block a commit.
  - ABSENT FROM HEAD but present on disk is a brand-new module, classified NEW. This is the
    one moment the size (M008) and duplicate-basename (M006) caps would help -- while the
    module is being written, before its commit lands -- so the fail-open must not swallow it.
    ``git ls-tree HEAD -- <path>`` returning empty against a resolvable HEAD is the
    falsifiable test that tells a brand-new module apart from a genuinely-unknown one.

HOOK-INDEPENDENT (finding #0369). Every git call goes through `gitrun`, which clears the
repository-local variables git exports to hooks. Inside a worktree's pre-commit hook the
exported `GIT_DIR` made `-C <file dir>` treat that directory as the work-tree top, so neither
pathspec below resolved: every committed module lost its add-date, read as absent from HEAD,
and was classified NEW. The classification is now the same in a hook as from a shell.

No try/except is needed (subprocess is the sanctioned IO seam of a CLI lint tool): a non-zero
git exit yields empty stdout, which we read as "no date" / "not in HEAD".

Test seam: SERENDA_LAWCHECK_NEW (a path-substring allowlist, separator ';') forces
is_new True for matching paths, so the M006/M008 falsifiability fixtures exercise the
post-cutoff branch deterministically without a future git date. Production is pure git.
"""
import os
from pathlib import Path

import gitrun

CUTOFF = "2026-06-29"
_NEW_ENV = "SERENDA_LAWCHECK_NEW"


def _forced_new(*, path: str) -> bool:
    raw = os.environ.get(_NEW_ENV, "")
    return any(frag and frag in path for frag in raw.split(";"))


def add_date(*, path: str) -> str | None:
    """Return the ISO add-date (date portion) of path, or None when git reports none.

    A None result no longer means "exempt" on its own (finding #0279): it means git found
    no committed add-date, which is true BOTH for a genuinely-unknown file and for a brand-
    new module absent at HEAD. Disambiguating the two is is_new's job; add_date reports only
    the raw fact and never fails open by itself.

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
    result = gitrun.run(
        args=["-C", str(target.parent), "log", "--follow", "--diff-filter=A",
              "--format=%aI", "--", str(target)],
        text=True,
    )
    first = result.stdout.strip().splitlines()
    if not first:
        return None
    return first[-1].strip()[:10]


def _absent_from_head(*, path: str) -> bool:
    """True when path is a brand-new module: HEAD resolves, it exists on disk, yet is absent
    from HEAD's tree (finding #0279).

    This is the "not at HEAD but present" case the fail-open must NOT swallow, kept apart
    from genuinely-unknown provenance -- git absent, no HEAD to resolve, or a path that IS
    in HEAD but carries no add-date on a shallow clone -- where every branch here returns
    False and is_new stays grandfathered. git is anchored at the file's own directory and
    handed the resolved absolute path, exactly as add_date does, so the answer is correct
    whatever the caller's cwd or the form of *path*.
    """
    target = Path(path).resolve()
    if not target.exists():
        return False
    head = gitrun.run(
        args=["-C", str(target.parent), "rev-parse", "--verify", "-q", "HEAD"], text=True)
    if head.returncode != 0:
        return False
    listed = gitrun.run(
        args=["-C", str(target.parent), "ls-tree", "HEAD", "--", str(target)], text=True)
    return not listed.stdout.strip()


def is_new(*, path: str) -> bool:
    """True only when path is post-CUTOFF or a brand-new module absent at HEAD (finding #0279).

    The test seam wins first, then a committed add-date grandfathers by date exactly as
    before; only when there is NO add-date does the ambiguity split -- a module absent from
    HEAD but present on disk is NEW, and genuinely-unknown provenance still fails open.
    """
    if _forced_new(path=path):
        return True
    date = add_date(path=path)
    if date is not None:
        return date > CUTOFF
    return _absent_from_head(path=path)
