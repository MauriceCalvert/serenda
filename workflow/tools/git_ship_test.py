"""Falsifiable checks for the one-gesture `ship` commit.

The checks pin the two halves of the 2026-09-21 ruling. The stage is BLANKET, so
``ship`` commits a tracked edit, commits a brand-new file with no prior ``git
add``, names what it newly tracks, and honours a custom message. And with
nothing to commit it PROMOTES instead of reporting nothing, which is what
retired ``sync.cmd``.

The falsifiable core is the negative controls: it must REFUSE off ``maurice``
without staging anything; it must refuse on a DETACHED head and promote nothing,
because that is a rebase mid-flight; and it must NOT stage an IGNORED file --
``.gitignore`` is the only thing standing between the main checkout's data blobs
and the history.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import git_ship  # noqa: E402


def _git(repo: Path, *args: str) -> str:
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True,
    )
    assert completed.returncode == 0, f"git {' '.join(args)}: {completed.stderr.strip()}"
    return completed.stdout.strip()


def _init(tmp_path: Path) -> Path:
    repo: Path = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "master")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "commit.gpgsign", "false")
    (repo / "tracked.txt").write_text("0\n", encoding="utf-8")
    _git(repo, "add", "tracked.txt")
    _git(repo, "commit", "-m", "base")
    _git(repo, "branch", "maurice")
    _git(repo, "checkout", "maurice")
    return repo


def _committed_paths(repo: Path) -> list[str]:
    """The paths the tip commit touched."""
    out: str = _git(repo, "show", "--pretty=", "--name-only", "HEAD")
    return [line for line in out.splitlines() if line]


def _ignoring(tmp_path: Path) -> Path:
    """A repo whose .gitignore is already COMMITTED -- so an ignore check measures
    the ignore gate alone, with no new file in play to confound it."""
    repo: Path = _init(tmp_path)
    (repo / ".gitignore").write_text("blob.bin\n", encoding="utf-8")
    _git(repo, "add", ".gitignore")
    _git(repo, "commit", "-m", "ignore the blob")
    return repo


def check_ships_tracked_edit_with_auto_message(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 0
    assert _git(repo, "log", "-1", "--format=%s") == "chore(maurice): tracked.txt"
    assert _git(repo, "status", "--porcelain") == ""  # nothing left dirty


def check_ships_a_new_file_without_a_prior_add(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "brand_new.txt").write_text("ship me\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 0
    assert _committed_paths(repo) == ["brand_new.txt"]
    assert _git(repo, "status", "--porcelain") == ""


def check_new_file_is_named_as_newly_tracked(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    (repo / "brand_new.txt").write_text("ship me\n", encoding="utf-8")
    git_ship.stage_all(repo)
    # the edit to an already-tracked file is NOT new reach; only the new file is
    assert git_ship.newly_tracked(repo) == ["brand_new.txt"]
    assert sorted(git_ship.staged_files(repo)) == ["brand_new.txt", "tracked.txt"]


def check_custom_message_is_used(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    assert git_ship.ship(repo, "why this edit") == 0
    assert _git(repo, "log", "-1", "--format=%s") == "why this edit"


def check_refuses_off_maurice(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    _git(repo, "checkout", "master")
    head_before: str = _git(repo, "rev-parse", "HEAD")
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    (repo / "brand_new.txt").write_text("not here\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 1
    assert _git(repo, "rev-parse", "HEAD") == head_before  # no commit
    assert git_ship.staged_files(repo) == []  # refused BEFORE staging anything


def check_does_not_stage_ignored_files(tmp_path: Path) -> None:
    repo: Path = _ignoring(tmp_path)
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    (repo / "blob.bin").write_text("a data blob that must stay out\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 0
    assert _committed_paths(repo) == ["tracked.txt"]  # the blob is NOT in the commit
    assert _git(repo, "ls-files", "blob.bin") == ""  # and is still untracked


def check_clean_tree_with_master_level_is_a_no_op(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    head_before: str = _git(repo, "rev-parse", "HEAD")
    assert git_ship.ship(repo, None) == 0
    assert _git(repo, "rev-parse", "HEAD") == head_before
    assert _git(repo, "rev-parse", "master") == head_before


def check_clean_tree_promotes_already_committed_work(tmp_path: Path) -> None:
    """The fold that retired sync.cmd: nothing to commit still advances master.

    The fixture installs no post-commit hook, so the commit below leaves master
    behind -- exactly what a mid-rebase commit does in the real checkout, where
    the hook is inert because HEAD is detached.
    """
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("committed by hand\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "already committed")
    head: str = _git(repo, "rev-parse", "HEAD")
    assert _git(repo, "rev-parse", "master") != head  # master is behind
    assert git_ship.ship(repo, None) == 0             # clean tree: promote only
    assert _git(repo, "rev-parse", "master") == head
    assert _git(repo, "rev-parse", "HEAD") == head    # and no new commit


def check_detached_head_refuses_and_promotes_nothing(tmp_path: Path) -> None:
    """A conflicted rebase leaves HEAD detached; ship must not move master then."""
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("committed by hand\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "already committed")
    master_before: str = _git(repo, "rev-parse", "master")
    _git(repo, "checkout", "-q", "--detach", "HEAD")
    assert git_ship.ship(repo, None) == 1
    assert _git(repo, "rev-parse", "master") == master_before


def check_only_ignored_files_changed_makes_no_commit(tmp_path: Path) -> None:
    repo: Path = _ignoring(tmp_path)
    head_before: str = _git(repo, "rev-parse", "HEAD")
    (repo / "blob.bin").write_text("still out\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 0
    assert _git(repo, "rev-parse", "HEAD") == head_before   # no empty commit
    assert _git(repo, "rev-parse", "master") == head_before  # promoted instead
