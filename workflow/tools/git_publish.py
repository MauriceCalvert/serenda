"""Promote the operator's ``maurice`` commits onto the shared ``master`` line.

Serenda's git model (CLAUDE.md) keeps ``master`` as the single shared
integration line and never checks it out: advancing it is a *ref move*, which is
what keeps parallel sessions race-free. The operator, though, works directly in
the main checkout on ``maurice`` -- and ``maurice`` sits DOWNSTREAM of ``master``,
so a change committed there reaches nobody and, worse, makes ``maurice`` diverge
so the follow-step (`merge --ff-only master`) every other session runs refuses.

This tool closes that gap. Run on every commit (the ``post-commit`` hook) and on
demand (``ship`` on a clean tree, which is the whole of the retired ``sync.cmd``),
it promotes the ``maurice`` tip onto ``master`` with a
compare-and-swap ref move -- ``master`` is never checked out, the working tree is
never touched -- so the operator's change is on the shared line the instant he
commits, and every worktree picks it up on its next ``git rebase master``.

If a parallel session advanced ``master`` in the gap, it AUTO-RECONCILES: it
rebases ``maurice`` onto the new ``master`` (``--autostash``, so a dirty tree is
carried through) and retries the promote. Only a genuine content CONFLICT -- the
operator's change and another session's touching the same lines -- needs his
hands; there it leaves the rebase in progress with instructions rather than
guessing at a merge.

Everything here is pure git plumbing (no project import), so the hook needs no
virtualenv and runs under git's bundled sh on Windows.

Usage:
    python workflow/tools/git_publish.py            (manual promote)
    python workflow/tools/git_publish.py --from-hook (quiet when nothing to do)
    ship                                             (the operator's entry: a
                                                      clean-tree ship promotes)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

WORKING_BRANCH: str = "maurice"
INTEGRATION_BRANCH: str = "master"
# A promote can lose the compare-and-swap to a parallel session, or need a rebase
# then a fresh CAS; bound the retry so a pathological race reports instead of spinning.
MAX_PROMOTE_ATTEMPTS: int = 10
# git state files whose presence means a merge/rebase/cherry-pick is mid-flight;
# never move refs under the operator while one is unresolved.
_OPERATION_MARKERS: tuple[str, ...] = (
    "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD",
    "rebase-merge", "rebase-apply", "BISECT_LOG",
)


def _run(toplevel: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run a git command in *toplevel* and return the completed process. No
    assert: callers that expect a non-zero exit (a lost CAS, an ancestry test,
    a rebase conflict) read ``returncode`` themselves."""
    return subprocess.run(
        ["git", "-C", str(toplevel), *args],
        capture_output=True,
        text=True,
    )


def _git(toplevel: Path, *args: str) -> str:
    """Run a git command that MUST succeed; return its stdout, stripped. The
    assert names the command and git's own stderr, so a failure names its fix."""
    completed: subprocess.CompletedProcess[str] = _run(toplevel, *args)
    assert completed.returncode == 0, (
        f"git {' '.join(args)} failed (exit {completed.returncode}): "
        f"{completed.stderr.strip()}"
    )
    return completed.stdout.strip()


def repo_toplevel() -> Path:
    """The working tree root of the checkout this was invoked in. Its branch
    decides whether we act, so a run from a worktree (on ``s/<topic>``) or a
    subdirectory resolves correctly and simply no-ops."""
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
    )
    assert completed.returncode == 0, (
        "not inside a git working tree: "
        f"{completed.stderr.strip()}"
    )
    return Path(completed.stdout.strip())


def current_branch(toplevel: Path) -> str:
    """The checked-out branch, or '' when detached / mid-operation."""
    return _run(toplevel, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()


def operation_in_progress(toplevel: Path) -> bool:
    """True while a merge, rebase, cherry-pick, revert or bisect is unresolved."""
    git_dir: Path = Path(_git(toplevel, "rev-parse", "--absolute-git-dir"))
    return any((git_dir / marker).exists() for marker in _OPERATION_MARKERS)


def _rev(toplevel: Path, ref: str) -> str:
    """The commit *ref* resolves to. Asserts the ref exists (both branches must)."""
    return _git(toplevel, "rev-parse", "--verify", f"{ref}^{{commit}}")


def _is_ancestor(toplevel: Path, ancestor: str, descendant: str) -> bool:
    """True iff *ancestor* is reachable from *descendant* (a clean ff is possible)."""
    return _run(
        toplevel, "merge-base", "--is-ancestor", ancestor, descendant,
    ).returncode == 0


def _cas_advance(toplevel: Path, branch: str, new: str, expected_old: str) -> bool:
    """Compare-and-swap *branch* from *expected_old* to *new*. Returns False --
    without moving anything -- if *branch* is no longer *expected_old*, i.e. a
    parallel session advanced it first. This is the race-safe primitive for
    moving an UNCHECKED-OUT integration ref forward."""
    return _run(
        toplevel, "update-ref", f"refs/heads/{branch}", new, expected_old,
    ).returncode == 0


def _reconcile_onto(toplevel: Path, target: str) -> bool:
    """Rebase the current branch onto *target*, carrying a dirty tree through
    with ``--autostash``. Returns True on a clean replay. On a real conflict it
    LEAVES the rebase in progress (the operator resolves it -- see
    ``_print_conflict_help``) and returns False; it does not abort, which would
    silently discard the reconcile it was asked to perform."""
    return _run(toplevel, "rebase", "--autostash", target).returncode == 0


def _print_conflict_help(target: str) -> None:
    """Tell the operator how to finish a reconcile that hit a content conflict."""
    # L016: explicit stream is the checker's sanctioned exemption for the
    # deliberate operator-facing reporting that is this tool's whole job.
    print(
        f"[publish] CONFLICT rebasing {WORKING_BRANCH} onto {target}: your change "
        f"and a parallel session's touch the same lines.\n"
        f"[publish] The rebase is left in progress. To finish:\n"
        f"[publish]   1. resolve the conflicted files, then `git add` them\n"
        f"[publish]   2. `git rebase --continue`  (repeat until the rebase ends)\n"
        f"[publish]   3. `ship`                    (promotes the result to {target})\n"
        f"[publish] Or abandon it with `git rebase --abort` and reconcile by hand.",
        file=sys.stderr,
    )


def promote(toplevel: Path, *, from_hook: bool) -> int:
    """Promote ``maurice`` onto ``master``; return a process exit code.

    No-ops (exit 0) unless the checkout is on ``maurice`` with no git operation
    in flight. Fast-forwards ``master`` when it can, auto-reconciles by rebase on
    a race, and reports a genuine conflict (exit 1) without stranding a half-move.
    """
    if current_branch(toplevel) != WORKING_BRANCH:
        return 0
    if operation_in_progress(toplevel):
        return 0

    for _ in range(MAX_PROMOTE_ATTEMPTS):
        master: str = _rev(toplevel, INTEGRATION_BRANCH)
        head: str = _rev(toplevel, "HEAD")
        if master == head:
            if not from_hook:
                # L016: see _print_conflict_help.
                print(f"[publish] {INTEGRATION_BRANCH} already up to date.",
                      file=sys.stdout)
            return 0
        if _is_ancestor(toplevel, master, head):
            if _cas_advance(toplevel, INTEGRATION_BRANCH, head, master):
                # L016: see _print_conflict_help.
                print(f"[publish] {INTEGRATION_BRANCH} -> {head[:9]} (fast-forward)",
                      file=sys.stdout)
                return 0
            continue  # lost the CAS: master moved under us -- re-read and retry
        # Diverged: a parallel session advanced master. Auto-reconcile by rebase,
        # then loop, where master is now an ancestor of the rewritten head.
        if not _reconcile_onto(toplevel, INTEGRATION_BRANCH):
            _print_conflict_help(INTEGRATION_BRANCH)
            return 1
        # L016: see _print_conflict_help.
        print(f"[publish] {INTEGRATION_BRANCH} advanced; rebased {WORKING_BRANCH}, "
              f"retrying promote", file=sys.stdout)

    # L016: see _print_conflict_help.
    print(f"[publish] could not promote to {INTEGRATION_BRANCH} after "
          f"{MAX_PROMOTE_ATTEMPTS} tries (persistent race); rerun ship",
          file=sys.stderr)
    return 1


def main() -> int:
    """Parse flags, locate the checkout, promote."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Promote maurice commits onto the shared master line.",
    )
    parser.add_argument(
        "--from-hook", action="store_true",
        help="invoked by the post-commit hook: stay silent when there is nothing to do",
    )
    args: argparse.Namespace = parser.parse_args()
    return promote(repo_toplevel(), from_hook=args.from_hook)


if __name__ == "__main__":
    raise SystemExit(main())
