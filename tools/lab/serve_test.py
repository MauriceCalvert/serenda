"""Falsifiable checks for the lab job lifecycle (serve._api_job / eviction).

The bug these pin: reading a finished job used to DELETE it, so a poll
whose HTTP response was dropped lost the result and every retry reported
"Unknown job". The contract now: terminal jobs are idempotently
re-readable, memory is bounded by oldest-first eviction at submit time,
running jobs are never evicted, and a genuinely unknown id is still
rejected (the rejection fixture -- a guard that never fires proves
nothing).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import serve  # noqa: E402


def _reset() -> None:
    serve._jobs.clear()


def check_terminal_read_is_idempotent() -> None:
    """Reading a finished job twice returns it both times (it used to be
    deleted on the first read -- the second read would then assert)."""
    _reset()
    serve._jobs["j1"] = {"status": "done", "runs": [{"id": 7}]}
    first: dict = serve._api_job("j1")
    second: dict = serve._api_job("j1")
    assert first is second
    assert second["runs"][0]["id"] == 7


def check_unknown_job_still_rejected() -> None:
    """A genuinely absent id still trips the guard."""
    _reset()
    with pytest.raises(AssertionError):
        serve._api_job("j404")


def check_eviction_drops_oldest_keeps_running() -> None:
    """Over the retention cap, the oldest terminal jobs are evicted while
    running jobs and the newest terminal jobs are kept."""
    _reset()
    serve._jobs["j1"] = {"status": "running"}  # oldest id, but must survive
    n: int = serve._JOB_RETENTION + 3
    for i in range(2, 2 + n):  # j2 .. j(n+1), all terminal
        serve._jobs[f"j{i}"] = {"status": "done", "runs": []}

    serve._evict_terminal_jobs()

    assert "j1" in serve._jobs  # running never evicted
    terminal_kept: list[str] = [k for k in serve._jobs if k != "j1"]
    assert len(terminal_kept) == serve._JOB_RETENTION
    for evicted in ("j2", "j3", "j4"):  # the three oldest terminal jobs
        assert evicted not in serve._jobs
    assert f"j{1 + n}" in serve._jobs  # newest retained


def check_eviction_noop_under_cap() -> None:
    """At or below the cap nothing is evicted."""
    _reset()
    for i in range(1, serve._JOB_RETENTION + 1):
        serve._jobs[f"j{i}"] = {"status": "done", "runs": []}

    serve._evict_terminal_jobs()

    assert len(serve._jobs) == serve._JOB_RETENTION
