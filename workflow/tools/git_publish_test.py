"""Falsifiable checks for the maurice->master promoter.

Each check builds a throwaway git repo with a ``master`` line and a ``maurice``
working branch, drives ``git_publish.promote`` against a real git, and pins one
behaviour. The falsifiable core is the negative controls: a checkout that is not
on ``maurice`` must NOT move ``master``, and a genuine content conflict must be
reported (exit 1) with the rebase LEFT in progress -- never silently swallowed.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import git_publish  # noqa: E402


def _git(repo: Path, *args: str) -> str:
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True,
    )
    assert completed.returncode == 0, f"git {' '.join(args)}: {completed.stderr.strip()}"
    return completed.stdout.strip()


def _commit(repo: Path, name: str, text: str, message: str) -> None:
    (repo / name).write_text(text, encoding="utf-8")
    _git(repo, "add", name)
    _git(repo, "commit", "-m", message)


def _init(tmp_path: Path) -> Path:
    """A repo on ``maurice`` == ``master`` at a shared base commit."""
    repo: Path = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "master")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "commit.gpgsign", "false")
    _commit(repo, "base.txt", "0\n", "base")
    _git(repo, "branch", "maurice")
    _git(repo, "checkout", "maurice")
    return repo


def check_noop_when_not_on_maurice(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    _git(repo, "checkout", "master")
    _commit(repo, "m.txt", "m\n", "on master directly")
    master_before: str = _git(repo, "rev-parse", "master")
    # On master, not maurice: the promoter must refuse to touch anything.
    assert git_publish.promote(repo, from_hook=True) == 0
    assert _git(repo, "rev-parse", "master") == master_before


def check_noop_when_already_up_to_date(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    master_before: str = _git(repo, "rev-parse", "master")
    assert git_publish.promote(repo, from_hook=True) == 0
    assert _git(repo, "rev-parse", "master") == master_before


def check_fast_forward_promotes_maurice_commit(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    _commit(repo, "a.txt", "a\n", "work on maurice")
    maurice_tip: str = _git(repo, "rev-parse", "maurice")
    assert git_publish.promote(repo, from_hook=True) == 0
    # master fast-forwarded to the maurice commit -- a pure ref move.
    assert _git(repo, "rev-parse", "master") == maurice_tip
    assert _git(repo, "rev-parse", "maurice") == maurice_tip


def check_reconcile_when_master_advanced_without_conflict(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    # master advances on its own line (a parallel session), touching a different file.
    _git(repo, "checkout", "master")
    _commit(repo, "b.txt", "b\n", "parallel session on master")
    _git(repo, "checkout", "maurice")
    _commit(repo, "a.txt", "a\n", "work on maurice")
    assert git_publish.promote(repo, from_hook=True) == 0
    # Auto-reconciled: master == maurice, and both commits survive.
    assert _git(repo, "rev-parse", "master") == _git(repo, "rev-parse", "maurice")
    assert (repo / "a.txt").exists() and (repo / "b.txt").exists()
    assert not git_publish.operation_in_progress(repo)


def check_conflict_leaves_rebase_in_progress_and_reports(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    # Both lines edit the SAME file differently -- an unresolvable auto-merge.
    _git(repo, "checkout", "master")
    _commit(repo, "base.txt", "master\n", "master edits base")
    _git(repo, "checkout", "maurice")
    _commit(repo, "base.txt", "maurice\n", "maurice edits base")
    master_before: str = _git(repo, "rev-parse", "master")
    # Reported as a failure, and NOT swallowed: rebase left in progress, master untouched.
    assert git_publish.promote(repo, from_hook=True) == 1
    assert git_publish.operation_in_progress(repo)
    assert _git(repo, "rev-parse", "master") == master_before
    _git(repo, "rebase", "--abort")
