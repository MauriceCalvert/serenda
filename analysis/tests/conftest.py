"""Fixtures for the analysis-harness tests. The corpus DBs are gitignored
(main-checkout only), so DB-backed tests skip when the DB is absent; set
SERENDA_CORPUS to the corpus dir (e.g. the main checkout's gestures/corpus) to run
them from a worktree."""
from __future__ import annotations

import os

import pytest


def _corpus_dir() -> str:
    env = os.environ.get("SERENDA_CORPUS")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(here, "..", "..", "gestures", "corpus"))


@pytest.fixture
def telemann_db() -> str:
    path = os.path.join(_corpus_dir(), "telemann.db")
    if not os.path.isfile(path):
        pytest.skip(f"telemann.db not available at {path} (set SERENDA_CORPUS)")
    return path


@pytest.fixture
def bach_db() -> str:
    path = os.path.join(_corpus_dir(), "bach.db")
    if not os.path.isfile(path):
        pytest.skip(f"bach.db not available at {path} (set SERENDA_CORPUS)")
    return path


@pytest.fixture
def canonical_db() -> str:
    """The live Bach corpus (canonical schema: movements, not pieces)."""
    path = os.path.join(_corpus_dir(), "canonical.db")
    if not os.path.isfile(path):
        pytest.skip(f"canonical.db not available at {path} (set SERENDA_CORPUS)")
    return path
