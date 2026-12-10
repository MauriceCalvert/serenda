"""Falsifiable checks for the external-worktree creator.

The pure helpers decide where the worktree lands and which inputs are legal.
The checks pin the sibling-not-nested path and the ``s/<topic>`` branch name,
and -- the falsifiable core -- prove that a slash, a space, or an empty topic
is REJECTED, since each would corrupt the branch ref or the worktree path.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wt  # noqa: E402

REPO: Path = Path(tempfile.gettempdir()) / "serenda"


def check_branch_name_is_flat_s_prefixed() -> None:
    assert wt.branch_name("figure-trading") == "s/figure-trading"


def check_worktree_dir_is_external_sibling() -> None:
    got: Path = wt.worktree_dir(REPO, "consort-floor")
    assert got == REPO.parent / "serenda-wt" / "consort-floor"
    # never nested inside the repo -- the whole point of an external worktree
    assert REPO not in got.parents


def check_validate_topic_accepts_flat_slug() -> None:
    wt.validate_topic("texture.v2_b-1")  # must not raise


def check_validate_topic_rejects_slash() -> None:
    with pytest.raises(AssertionError):
        wt.validate_topic("a/b")


def check_validate_topic_rejects_space() -> None:
    with pytest.raises(AssertionError):
        wt.validate_topic("two words")


def check_validate_topic_rejects_empty() -> None:
    with pytest.raises(AssertionError):
        wt.validate_topic("")


def check_local_config_is_copied_to_a_new_worktree(tmp_path: Path) -> None:
    main, target = tmp_path / "main", tmp_path / "wt"
    (main / ".claude").mkdir(parents=True)
    (main / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
    (main / ".claude" / "settings.local.json").write_text("{}", encoding="utf-8")
    (main / ".agents" / "skills").mkdir(parents=True)
    target.mkdir()
    assert wt.copy_local_config(main, target) == [".claude", ".agents"]
    assert (target / ".claude" / "settings.json").is_file()
    assert not (target / ".claude" / "settings.local.json").exists(), "personal settings must not travel"
    assert (target / ".agents" / "skills").is_dir()


def check_local_config_is_not_overwritten_and_a_missing_source_is_skipped(tmp_path: Path) -> None:
    main, target = tmp_path / "main", tmp_path / "wt"
    (main / ".claude").mkdir(parents=True)
    (main / ".claude" / "settings.json").write_text("main", encoding="utf-8")
    (target / ".claude").mkdir(parents=True)
    (target / ".claude" / "settings.json").write_text("mine", encoding="utf-8")
    assert wt.copy_local_config(main, target) == []
    assert (target / ".claude" / "settings.json").read_text(encoding="utf-8") == "mine"
