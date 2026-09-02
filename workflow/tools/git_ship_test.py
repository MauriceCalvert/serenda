"""Falsifiable checks for the one-gesture `ship` commit.

The checks pin that ``ship`` commits a tracked edit and honours a custom message.
The falsifiable core is the negative controls: it must REFUSE off ``maurice``,
must NOT stage untracked files (which in the real checkout are data blobs that
belong out of git), and must create no commit when there is nothing tracked to
ship.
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


def check_ships_tracked_edit_with_auto_message(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "tracked.txt").write_text("edited\n", encoding="utf-8")
    assert git_ship.ship(repo, None) == 0
    assert _git(repo, "log", "-1", "--format=%s") == "chore(maurice): tracked.txt"
    assert _git(repo, "status", "--porcelain") == ""  # nothing left dirty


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
    assert git_ship.ship(repo, None) == 1
    assert _git(repo, "rev-parse", "HEAD") == head_before  # no commit


def check_does_not_stage_untracked_files(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    (repo / "new_blob.txt").write_text("do not ship me\n", encoding="utf-8")
    head_before: str = _git(repo, "rev-parse", "HEAD")
    assert git_ship.ship(repo, None) == 0  # nothing tracked changed
    assert _git(repo, "rev-parse", "HEAD") == head_before
    # the untracked file is still untracked, not committed
    assert "new_blob.txt" in _git(repo, "status", "--porcelain")


def check_nothing_to_ship_on_clean_tree(tmp_path: Path) -> None:
    repo: Path = _init(tmp_path)
    head_before: str = _git(repo, "rev-parse", "HEAD")
    assert git_ship.ship(repo, None) == 0
    assert _git(repo, "rev-parse", "HEAD") == head_before
