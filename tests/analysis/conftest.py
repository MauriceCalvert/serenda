"""Fixtures for the analysis-harness tests. The corpus DBs are gitignored
(main-checkout only), so DB-backed tests skip when the DB is absent; set
SERENDA_CORPUS to the corpus dir (e.g. the main checkout's corpus/) to run
them from a worktree.

A MISSING DB is a skip; a missing corpus DIRECTORY is a hard error. The two mean
different things and must not collapse into one another: the first is "you are in a
worktree", the second is "the path this file computes is wrong". Skipping on both is
how a relocation goes green -- 118 passed / 17 skipped in 1.3s reads as success next
to 135 passed in ~120s unless someone is watching the wall-clock. `corpus/` carries a
tracked barok.sql, so the directory exists in a fresh checkout even with no DBs in it.
"""
from __future__ import annotations

import os

import pytest


def _corpus_dir() -> str:
    env = os.environ.get("SERENDA_CORPUS")
    if env:
        assert os.path.isdir(env), (
            f"SERENDA_CORPUS={env!r} is not a directory; point it at a corpus dir "
            "holding the composer .db files (the main checkout's corpus/)")
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.normpath(os.path.join(here, "..", "..", "corpus"))
    assert os.path.isdir(path), (
        f"corpus dir not found at {path} -- the repo-relative path this conftest "
        "computes is wrong (the tree moved?), which is a defect, not a reason to "
        "skip. Set SERENDA_CORPUS to override.")
    return path


def _db_or_skip(*, name: str) -> str:
    """The named DB, or a skip -- absent DBs are the worktree case, not a fault."""
    path = os.path.join(_corpus_dir(), name)
    if not os.path.isfile(path):
        pytest.skip(f"{name} not available at {path} (set SERENDA_CORPUS)")
    return path


@pytest.fixture
def telemann_db() -> str:
    return _db_or_skip(name="telemann.db")


@pytest.fixture
def bach_db() -> str:
    return _db_or_skip(name="bach.db")


@pytest.fixture
def canonical_db() -> str:
    """The live Bach corpus (canonical schema: movements, not pieces)."""
    return _db_or_skip(name="canonical.db")
