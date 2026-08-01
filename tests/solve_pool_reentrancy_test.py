"""The shared solve pool must not deadlock against itself (#0233).

`solve_batch` fans out over a module-global, never-shut-down `ThreadPoolExecutor` and
waits on it inline. Its safety rested on a DOCSTRING claim -- "the two searches never
overlap" -- that nothing enforced, while both `countersubject._solve_best_cs_safe` and
`continuation.search_continuations` reach it. A task running ON the pool that calls
`solve_batch` again submits to the same bounded pool and blocks waiting for a worker that
cannot be freed: every worker parked on a future that needs a worker.

Nothing rescues that. Each solve runs under a DETERMINISTIC-time budget (#0020) -- CP-SAT
work units, not wall-clock -- so a blocked solve accumulates no work units and the budget
never trips. "65-75 threads alive at near-zero CPU and the OS timeouts stop firing" is
exactly that shape.

Every check here is bounded by a WALL-CLOCK ceiling and run on a daemon thread, so a
regression FAILS instead of hanging the suite -- which is the one thing a deadlock test
must get right.

The solver itself is stubbed. The defect is in the pool, not in CP-SAT, and a real solve
would put minutes between the fixture and its answer.
"""
from __future__ import annotations

import os
import threading

import pytest

from subject_generator import solve_pool

_CEILING_S = 20.0        # generous: the work is microseconds, the failure is forever
_OUTER = 4               # outer batch >= pool size, so every worker is occupied
_INNER = 3


class _Ctx:
    """Stands in for a SolverContext: the pool never inspects one."""


def _reset_pool(*, workers: int) -> None:
    """Force a fresh pool of a known size. The pool is a process-wide singleton built on
    first use, so a test that did not reset it would inherit whatever the suite built."""
    if solve_pool._pool is not None:
        solve_pool._pool.shutdown(wait=False)
    solve_pool._pool = None
    os.environ[solve_pool._WORKERS_ENV] = str(workers)


def _bounded(work) -> None:
    """Run `work` on a daemon thread and fail if it outlives the ceiling."""
    done = threading.Event()
    thread = threading.Thread(target=lambda: (work(), done.set()), daemon=True)
    thread.start()
    assert done.wait(timeout=_CEILING_S), (
        f"solve_batch did not finish within {_CEILING_S:.0f}s -- the pool is deadlocked "
        f"against itself, which is #0233. The thread is a daemon so the suite still exits.")


def check_a_nested_solve_batch_completes_rather_than_hanging(monkeypatch) -> None:
    """THE REJECT FIXTURE. Every worker is busy AND every worker calls back in: against
    the un-fixed code this is the textbook ThreadPoolExecutor deadlock, and it never
    returns."""
    _reset_pool(workers=_OUTER)
    monkeypatch.setattr(solve_pool, "solve_pitch_sequence",
                        lambda ctx: ([1], [0]))

    def nested(_ctx):
        return solve_pool.solve_batch([_Ctx() for _ in range(_INNER)])

    def work() -> None:
        pool = solve_pool._pool_get()
        inner = list(pool.map(
            lambda c: (setattr(solve_pool._worker, "on_pool", True), nested(c))[1],
            [_Ctx() for _ in range(_OUTER)]))
        assert len(inner) == _OUTER
        assert all(len(batch) == _INNER for batch in inner), inner

    _bounded(work)


def check_a_nested_batch_returns_the_same_answers_as_a_flat_one(monkeypatch) -> None:
    """Solving inline must not change the RESULT. `solve_batch` is documented as
    byte-identical to the serial loop, so running serially is one of its permitted
    schedules -- and this pins that the inline path still returns one answer per context,
    in input order."""
    _reset_pool(workers=2)
    monkeypatch.setattr(solve_pool, "solve_pitch_sequence",
                        lambda ctx: ([id(ctx)], []))
    ctxs = [_Ctx() for _ in range(5)]
    flat = solve_pool.solve_batch(ctxs)
    solve_pool._worker.on_pool = True
    nested = solve_pool.solve_batch(ctxs)
    solve_pool._worker.on_pool = False
    assert flat == nested, "the inline path disagreed with the pooled one"


def check_the_pool_thread_flag_is_off_on_an_ordinary_caller() -> None:
    """A flag that were always on would make the deadlock check vacuous: everything
    would take the inline path and the pool would never be used at all."""
    assert not solve_pool.on_pool_thread()


def check_a_later_env_write_is_still_observed(monkeypatch) -> None:
    """The second half of the finding. `SOLVE_WORKERS` was read at IMPORT, so
    `compose_run`'s write -- 150 lines after its own top-level engine import -- could not
    affect its own process, and any entry point that did not go through a spawned child
    silently got one thread per core."""
    monkeypatch.setenv(solve_pool._WORKERS_ENV, "3")
    assert solve_pool.solve_workers() == 3
    monkeypatch.setenv(solve_pool._WORKERS_ENV, "7")
    assert solve_pool.solve_workers() == 7, (
        "the worker count is cached, so an entry point setting it after import is ignored")


def check_the_pool_is_built_at_the_size_the_env_asks_for(monkeypatch) -> None:
    """...and the read reaches the POOL, not just the accessor."""
    _reset_pool(workers=2)
    monkeypatch.setattr(solve_pool, "solve_pitch_sequence", lambda ctx: None)
    solve_pool.solve_batch([_Ctx(), _Ctx()])
    assert solve_pool._pool is not None
    assert solve_pool._pool._max_workers == 2


def check_an_empty_batch_and_a_single_context_skip_the_pool(monkeypatch) -> None:
    _reset_pool(workers=2)
    monkeypatch.setattr(solve_pool, "solve_pitch_sequence", lambda ctx: ([9], []))
    assert solve_pool.solve_batch([]) == []
    assert solve_pool.solve_batch([_Ctx()]) == [([9], [])]
    assert solve_pool._pool is None, "a one-context batch built a pool it does not need"


@pytest.fixture(autouse=True)
def _restore_pool():
    """Leave the process as found: the pool is a global, and a test that shrank it to two
    workers must not slow every later solve in the session."""
    yield
    _reset_pool(workers=os.cpu_count() or 1)
    os.environ.pop(solve_pool._WORKERS_ENV, None)
    solve_pool._worker.on_pool = False
