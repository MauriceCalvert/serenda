"""Falsifiers for the GitHub snapshot publisher (workflow/tools/github_publish.py): history stays private, only the
tree travels, and a file that must not be published refuses the publish."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import github_publish as gp  # noqa: E402


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def _commit(repo: Path, files: dict[str, bytes | None], message: str) -> None:
    for name, data in files.items():
        path = repo / name
        if data is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    _git(repo, "add", "--all")
    _git(repo, "commit", "-q", "-m", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "-q", "-b", "master")
    _git(tmp_path, "config", "user.name", "T")
    _git(tmp_path, "config", "user.email", "t@example.org")
    _commit(tmp_path, {"a.txt": b"one", "workflow/completed/20260101-000000000000_first-entry.md": b"x"}, "private 1")
    return tmp_path


def check_the_first_publish_is_one_root_commit_with_the_masters_tree(repo: Path) -> None:
    commit = gp.publish_commit("master", cwd=repo)
    assert commit and _git(repo, "rev-parse", "public") == commit
    assert _git(repo, "rev-list", "--count", "public") == "1", "no private history may be reachable"
    assert _git(repo, "rev-parse", "public^{tree}") == _git(repo, "rev-parse", "master^{tree}")


def check_the_private_commit_messages_and_old_files_do_not_reach_the_public_branch(repo: Path) -> None:
    _commit(repo, {"secret.txt": b"old"}, "private message that must stay")
    _commit(repo, {"secret.txt": None}, "remove it again")
    gp.publish_commit("master", cwd=repo)
    log = _git(repo, "log", "public", "--format=%B")
    assert "private message" not in log and "private 1" not in log
    assert "secret.txt" not in _git(repo, "ls-tree", "-r", "--name-only", "public")
    assert "secret.txt" not in _git(repo, "rev-list", "--objects", "public")


def check_a_second_publish_adds_one_commit_listing_the_new_log_entries(repo: Path) -> None:
    first = gp.publish_commit("master", cwd=repo)
    _commit(repo, {"a.txt": b"two", "workflow/completed/20260202-000000000000_added-a-thing.md": b"y"}, "private 2")
    second = gp.publish_commit("master", cwd=repo)
    assert second and second != first
    assert _git(repo, "rev-list", "--count", "public") == "2"
    assert _git(repo, "rev-parse", "public~1") == first
    assert "- added a thing" in _git(repo, "log", "-1", "--format=%B", "public")


def check_an_unchanged_tree_publishes_nothing(repo: Path) -> None:
    gp.publish_commit("master", cwd=repo)
    assert gp.publish_commit("master", cwd=repo) is None
    assert _git(repo, "rev-list", "--count", "public") == "1"


@pytest.mark.parametrize("name", [".claude/settings.json", "src/.hidden/x.py", "audio/x.flac", "corpus/x.db"])
def check_a_file_that_must_not_be_published_refuses_the_publish(repo: Path, name: str) -> None:
    _commit(repo, {name: b"x"}, "tracked by mistake")
    with pytest.raises(AssertionError, match=name.split("/")[-1]):
        gp.publish_commit("master", cwd=repo)
    assert subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/heads/public"], cwd=repo).returncode != 0


def check_a_dot_file_is_fine_but_an_oversize_file_is_refused() -> None:
    assert gp.refusals([(10, ".gitignore"), (10, "a/.gitattributes")]) == []
    assert gp.refusals([(200, "big.bin")], max_blob=100)
    assert gp.refusals([(50, "ok.bin")], max_blob=100) == []
