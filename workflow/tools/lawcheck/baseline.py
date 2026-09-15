"""Report only the violations a commit INTRODUCES, measured against its own parents.

The hook's contract has always been *"pre-existing violations never block a commit; any
file you touch must comply"* -- but it was implemented by filtering FILES, using "you
staged this file" as a proxy for "you own its violations". The proxy is false twice:

  * **A merge commit.** `git diff --cached` compares the index against the FIRST parent,
    so every file the other side changed reads as staged. The hook then lints files nobody
    touched and fails on their pre-existing violations. Measured 2026-08-05: merging
    `master` into a branch linted 27 incoming files and blocked on two of master's own
    (`device_schedule_model.py` module 82, `figuration_spun_peer.py` a 32-statement
    function), neither of them touched by the branch.
  * **An ordinary commit into a file that already breaks a law.** A one-line docstring
    correction to a 102-statement module is blocked by the 102, which the commit did not
    cause and does not change.

Both are one bug: the FILE is the unit where the VIOLATION should be. This module makes
the comparison the contract already describes -- lint the content, lint the parents, keep
what is new.

**Identity** is `(law, path, scope)`: `scope` is empty for a file- or module-level finding
and the function name for a function-level one, so two functions over the size cap in one
file stay distinct while a line-number shift never reads as a new violation.

**New** means the staged COUNT for an identity exceeds the baseline count (you added a
second `try` to a file that had one), or the staged MAGNITUDE exceeds the baseline
magnitude (you grew an over-cap module from 82 statements to 83). The magnitude test is
what keeps "don't make it worse" enforceable without also blocking an improvement:
shrinking that module to 81 is not a new violation and must not be reported as one.

Where two parents disagree, the baseline is the MAX over them: a violation present in
either parent is pre-existing, because the merger authored neither.

git runs through `gitrun`, the seam shared with `gitdate` (#0369): the repository is found
from the root handed in (`-C`), never from the `GIT_DIR` a worktree's hook exports. That
variable happens to agree with the root here (a hook runs at the work-tree top), so this module
was never misled; it goes through the same seam so no lawcheck git call depends on that
coincidence. A non-zero git exit reads as "no baseline", which fails OPEN (everything is
reported) rather than silently passing a commit.
"""
from pathlib import Path

import gitrun
from violation import Violation

# HEAD is the parent of an ordinary commit; MERGE_HEAD exists only while a merge is
# resolving and is the other parent. Both are consulted, and neither is required: an
# initial commit has no HEAD and every violation in it is correctly new.
_PARENT_REVS = ("HEAD", "MERGE_HEAD")


def revisions(*, root: str) -> list[str]:
    """The parent revisions that exist right now -- HEAD, plus MERGE_HEAD while merging."""
    out: list[str] = []
    for rev in _PARENT_REVS:
        done = gitrun.run(args=["-C", root, "rev-parse", "--verify", "-q", rev], text=False)
        if done.returncode == 0:
            out.append(rev)
    return out


def _relative(*, root: str, path: str) -> str:
    """A git pathspec for *path*: repo-relative, forward slashes."""
    here = Path(path)
    if here.is_absolute():
        here = here.relative_to(Path(root))
    return here.as_posix()


def source_at(*, root: str, rev: str, path: str) -> str | None:
    """The file's content at *rev*, or None when it does not exist there (a new file)."""
    done = gitrun.run(
        args=["-C", root, "show", f"{rev}:{_relative(root=root, path=path)}"], text=False)
    if done.returncode != 0:
        return None
    # Never raise while establishing a baseline: a file that does not decode is one whose
    # violations we cannot count, and failing open reports them rather than hiding them.
    return done.stdout.decode(encoding="utf-8", errors="replace")


def _tally(violations: list[Violation]) -> tuple[dict, dict]:
    """Per identity, how many violations and the largest magnitude among them."""
    counts: dict[tuple[str, str, str], int] = {}
    peaks: dict[tuple[str, str, str], int] = {}
    for found in violations:
        key = (found.law, found.path, found.scope)
        counts[key] = counts.get(key, 0) + 1
        peaks[key] = max(peaks.get(key, 0), found.magnitude or 0)
    return counts, peaks


def introduced(*, staged: list[Violation],
               baselines: list[list[Violation]]) -> list[Violation]:
    """The subset of *staged* that no parent already accounts for, in staged order."""
    counts: dict[tuple[str, str, str], int] = {}
    peaks: dict[tuple[str, str, str], int] = {}
    for group in baselines:
        group_counts, group_peaks = _tally(group)
        for key, tally in group_counts.items():
            counts[key] = max(counts.get(key, 0), tally)
        for key, peak in group_peaks.items():
            peaks[key] = max(peaks.get(key, 0), peak)
    seen: dict[tuple[str, str, str], int] = {}
    out: list[Violation] = []
    for found in staged:
        key = (found.law, found.path, found.scope)
        seen[key] = seen.get(key, 0) + 1
        extra = seen[key] > counts.get(key, 0)
        worse = (found.magnitude or 0) > peaks.get(key, 0)
        if extra or worse:
            out.append(found)
    return out
