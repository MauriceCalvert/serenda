"""One-gesture commit for the operator's ``maurice`` flow: ``ship``.

Stages every change in the main checkout -- modifications, deletions AND new
files -- commits them (an auto message unless you pass one), and lets the
``post-commit`` hook promote the commit onto the shared ``master`` line
(git_publish.py). So sharing your work is a single word: no ``git add``, no
message to write, no ``master`` step.

With nothing to commit it PROMOTES instead of reporting nothing (operator ruling
2026-09-21, which retired the separate ``sync.cmd``): a promote without a commit
is needed after a conflicted auto-reconcile, because the post-commit hook is
inert while HEAD is detached mid-rebase. One word covers both halves of the one
intention -- put my work on master.

``git add --all`` is the whole staging policy (operator ruling 2026-09-21,
replacing the earlier tracked-only ``git add --update``), which makes
``.gitignore`` the SINGLE place deciding what stays out of git rather than
splitting that decision between a file and a tool. The main checkout's bulk --
the corpus DBs, ``output/``, ``publish/``, ``out/``, ``samples_full/``, the
generated sample and subject trees, the unbounded subject dumps -- is ignored
there by name, so a blanket stage cannot reach it. What the stage newly tracks
is NAMED on stdout before the commit, so a wrong sweep is visible the moment it
happens instead of being discovered later in the history.

Refuses anywhere but ``maurice``: a worktree session commits on its own
``s/<topic>`` branch, not through here.

Usage:
    ship                    (commit every change with an auto message)
    ship "why this edit"    (commit with your own message)
    ship                    (on a clean tree: promote maurice onto master)
    ship.cmd                (the shim at the repo root)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import git_publish  # noqa: E402  -- reuse the checkout + branch helpers

# How many changed file names to name in an auto-generated commit message before
# collapsing the rest to a "+N more" count.
_MSG_FILES_SHOWN: int = 2


def _capture(toplevel: Path, *args: str) -> str:
    """Run a git command that must succeed and return its stdout, stripped."""
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "-C", str(toplevel), *args], capture_output=True, text=True,
    )
    assert completed.returncode == 0, (
        f"git {' '.join(args)} failed (exit {completed.returncode}): "
        f"{completed.stderr.strip()}"
    )
    return completed.stdout.strip()


def stage_all(toplevel: Path) -> None:
    """Stage every non-ignored change: modifications, deletions and new files."""
    _capture(toplevel, "add", "--all")


def staged_files(toplevel: Path) -> list[str]:
    """The paths currently staged for commit."""
    out: str = _capture(toplevel, "diff", "--cached", "--name-only")
    return [line for line in out.splitlines() if line]


def newly_tracked(toplevel: Path) -> list[str]:
    """The staged paths git did not track before -- the blanket stage's new reach."""
    out: str = _capture(
        toplevel, "diff", "--cached", "--name-only", "--diff-filter=A",
    )
    return [line for line in out.splitlines() if line]


def auto_message(files: list[str]) -> str:
    """A terse commit message naming the changed files."""
    shown: str = ", ".join(files[:_MSG_FILES_SHOWN])
    extra: str = (
        f" (+{len(files) - _MSG_FILES_SHOWN} more)"
        if len(files) > _MSG_FILES_SHOWN else ""
    )
    return f"chore(maurice): {shown}{extra}"


def ship(toplevel: Path, message: str | None) -> int:
    """Stage every non-ignored change and commit it; return a process exit code.

    The post-commit hook promotes the result to ``master``. With nothing to
    commit, promotes directly instead. Refuses off ``maurice`` -- which includes
    a detached HEAD mid-rebase, so a conflicted reconcile must be finished first.
    """
    if git_publish.current_branch(toplevel) != git_publish.WORKING_BRANCH:
        # L016: explicit stream is the checker's sanctioned exemption for a CLI's
        # deliberate operator-facing reporting.
        print(
            f"[ship] refused: not on {git_publish.WORKING_BRANCH}. A worktree "
            f"session commits on its own s/<topic> branch.",
            file=sys.stderr,
        )
        return 1

    stage_all(toplevel)
    files: list[str] = staged_files(toplevel)
    if not files:
        # Nothing new to commit is NOT nothing to do: work already committed can
        # still be waiting to reach master, because the post-commit hook is inert
        # while HEAD is detached -- exactly the state a conflicted auto-reconcile
        # ends in. So ship finishes the promote itself (it is the same gesture,
        # "put my work on master"), which is why there is no separate sync.cmd.
        # L016: see above.
        print("[ship] nothing to commit; promoting", file=sys.stdout)
        return git_publish.promote(toplevel, from_hook=False)

    added: list[str] = newly_tracked(toplevel)
    if added:
        # L016: see above. Naming every newly-tracked path is the safety half of
        # the blanket stage -- a file git has never carried enters the permanent
        # history here, so it is announced rather than slipped in.
        print(f"[ship] now tracked: {', '.join(added)}", file=sys.stdout)

    # Inherit stdio so the pre-commit gate's output (and the post-commit hook's
    # promote line) reach the operator live. A gate failure aborts the commit and
    # its non-zero exit propagates -- nothing reaches master until it is clean.
    completed: subprocess.CompletedProcess[bytes] = subprocess.run(
        ["git", "-C", str(toplevel), "commit", "-m", message or auto_message(files)],
    )
    return completed.returncode


def main() -> int:
    """Parse an optional message, locate the checkout, ship."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Commit every change on maurice; the hook promotes to master.",
    )
    parser.add_argument(
        "message", nargs="?", default=None,
        help="commit message; omitted, an auto message names the changed files",
    )
    args: argparse.Namespace = parser.parse_args()
    return ship(git_publish.repo_toplevel(), args.message)


if __name__ == "__main__":
    raise SystemExit(main())
