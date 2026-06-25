"""Falsifiable checks for the external-worktree creator.

The pure helpers decide where the worktree lands and which inputs are legal.
The checks pin the sibling-not-nested path and the ``s/<topic>`` branch name,
and -- the falsifiable core -- prove that a slash, a space, or an empty topic
is REJECTED, since each would corrupt the branch ref or the worktree path.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wt  # noqa: E402

REPO: Path = Path("D:/projects/Barok/barok/source/serenda")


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
