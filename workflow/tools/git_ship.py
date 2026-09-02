"""One-gesture commit for the operator's ``maurice`` flow: ``ship``.

Stages the tracked changes in the main checkout, commits them (an auto message
unless you pass one), and lets the ``post-commit`` hook promote the commit onto
the shared ``master`` line (git_publish.py). So sharing your work is a single
word -- no ``git add``, no message to write, no ``master`` step.

It stages TRACKED modifications only (``git add -u``), never untracked files: the
main checkout carries untracked data blobs and orphan subject frames that must
stay out of git (CLAUDE.md / MEMORY), and a blind ``git add -A`` would sweep them
in. A genuinely new file is shared by ``git add``-ing it first, then ``ship`` --
new files are deliberate.

Refuses anywhere but ``maurice``: a worktree session commits on its own
``s/<topic>`` branch, not through here.

Usage:
    ship                    (commit tracked changes with an auto message)
    ship "why this edit"    (commit with your own message)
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


def stage_tracked(toplevel: Path) -> None:
    """Stage modifications and deletions of already-tracked files only."""
    _capture(toplevel, "add", "--update")


def staged_files(toplevel: Path) -> list[str]:
    """The paths currently staged for commit."""
    out: str = _capture(toplevel, "diff", "--cached", "--name-only")
    return [line for line in out.splitlines() if line]


def untracked_count(toplevel: Path) -> int:
    """How many untracked, non-ignored files exist -- for the 'not shipped' hint."""
    out: str = _capture(toplevel, "ls-files", "--others", "--exclude-standard")
    return len([line for line in out.splitlines() if line])


def auto_message(files: list[str]) -> str:
    """A terse commit message naming the changed files."""
    shown: str = ", ".join(files[:_MSG_FILES_SHOWN])
    extra: str = (
        f" (+{len(files) - _MSG_FILES_SHOWN} more)"
        if len(files) > _MSG_FILES_SHOWN else ""
    )
    return f"chore(maurice): {shown}{extra}"


def ship(toplevel: Path, message: str | None) -> int:
    """Stage tracked changes and commit them; return a process exit code.

    The post-commit hook promotes the result to ``master``. Refuses off
    ``maurice``; commits nothing (exit 0) when there is nothing tracked to ship.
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

    stage_tracked(toplevel)
    files: list[str] = staged_files(toplevel)
    if not files:
        untracked: int = untracked_count(toplevel)
        hint: str = (
            f" ({untracked} untracked file(s) not shipped -- `git add` them first)"
            if untracked else ""
        )
        # L016: see above.
        print(f"[ship] nothing to ship{hint}", file=sys.stdout)
        return 0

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
        description="Commit tracked changes on maurice; the hook promotes to master.",
    )
    parser.add_argument(
        "message", nargs="?", default=None,
        help="commit message; omitted, an auto message names the changed files",
    )
    args: argparse.Namespace = parser.parse_args()
    return ship(git_publish.repo_toplevel(), args.message)


if __name__ == "__main__":
    raise SystemExit(main())
