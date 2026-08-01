"""A single process-wide pool for INDEPENDENT CP-SAT pitch-sequence solves.

Two searches in the subject pipeline solve many mutually independent
``solve_pitch_sequence`` problems in what used to be serial python loops: the
countersubject candidate search (``countersubject._solve_best_cs_safe``) and the
subject continuation search (``continuation.search_continuations``). Each solve
runs ``num_workers=1`` under a DETERMINISTIC-time budget (#0020), so its
incumbent does NOT depend on how many sibling solves share the machine --
solving a batch concurrently is byte-identical to solving it one at a time, only
faster (the solve is ~97% GIL-released C++).

One bounded pool shared across both searches keeps concurrent solves at most
one-over-the-cores. A multi-seed batch (``compose.py``'s ProcessPool) sets
``SERENDA_CS_SOLVE_WORKERS`` lower so the per-process pools do not oversubscribe
the shared machine.

RE-ENTRANCY IS HANDLED, NOT ASSUMED AWAY (#0233). This module used to rest on a
docstring claim -- "the two searches never overlap: the continuation generator is
paused at each yield while the per-candidate countersubject search runs" -- that
nothing enforced. Both ``countersubject._solve_best_cs_safe`` and
``continuation.search_continuations`` reach ``solve_batch``, so any call path that
let a task ALREADY RUNNING on the pool call it again would submit to the same
bounded pool and block waiting for a worker that cannot be freed: every worker
parked on a future that needs a worker. That is the textbook ``ThreadPoolExecutor``
deadlock, and it matches the reported symptom exactly -- 65-75 threads alive at
near-zero CPU with no timeout firing, because each solve's budget is
DETERMINISTIC-time (#0020) and a blocked solve accumulates no work units, so
nothing ever trips.

A nested call therefore solves INLINE on the calling worker. That costs nothing in
correctness: ``solve_batch`` is already documented as byte-identical to the serial
loop, so running the batch serially IS one of its permitted schedules.
"""

import os
import threading
from concurrent.futures import ThreadPoolExecutor

from subject_generator.solver import SolverContext, solve_pitch_sequence

# The env override lets a multi-seed batch divide the cores across its
# seed-processes (see compose.py). The name keeps the historical ``CS`` spelling --
# it is the same knob compose.py already sets.
_WORKERS_ENV: str = "SERENDA_CS_SOLVE_WORKERS"

_pool: ThreadPoolExecutor | None = None
_pool_lock: threading.Lock = threading.Lock()
# "This thread is a pool worker." Set once inside the worker and never cleared: a
# pool thread is one for its whole life. A thread-local rather than a name check,
# because a thread NAME is a label anything may set and this is load-bearing.
_worker: threading.local = threading.local()


def solve_workers() -> int:
    """How many solves may run at once -- read when the pool is BUILT, not at import.

    It used to be an import-time module constant, so ``compose_run``'s write to the
    env var could not affect its own process: the top-level ``from driver import
    compose`` had already imported the engine 150 lines earlier. It reached children
    only because Windows ``spawn`` snapshots ``os.environ``, and any other entry
    point -- a direct call, a test, a tool -- silently got a pool one thread per core
    (48 on the machine this was found on). Reading here, at first solve, means every
    entry point observes what it set.
    """
    return max(1, int(os.environ.get(_WORKERS_ENV, os.cpu_count() or 1)))


def _pool_get() -> ThreadPoolExecutor:
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                _pool = ThreadPoolExecutor(
                    max_workers=solve_workers(), thread_name_prefix="solve",
                )
    return _pool


def _solve_on_worker(ctx: SolverContext) -> tuple[list[int], list[int]] | None:
    _worker.on_pool = True
    return solve_pitch_sequence(ctx=ctx)


def on_pool_thread() -> bool:
    """True when the caller is itself running on the solve pool."""
    return bool(getattr(_worker, "on_pool", False))


def solve_batch(
    ctxs: list[SolverContext],
) -> list[tuple[list[int], list[int]] | None]:
    """Solve every context, in parallel, returning solutions in INPUT order.

    Byte-identical to ``[solve_pitch_sequence(ctx=c) for c in ctxs]``: each solve
    is independent and deterministic-time-bounded (#0020), so concurrency cannot
    change any incumbent -- only the wall-clock falls. A single context skips the
    pool (no thread hand-off); an empty list returns ``[]``; a call from a thread
    already ON the pool runs serially rather than deadlocking against it."""
    if not ctxs:
        return []
    if len(ctxs) == 1 or on_pool_thread():
        return [solve_pitch_sequence(ctx=c) for c in ctxs]
    pool: ThreadPoolExecutor = _pool_get()
    return list(pool.map(_solve_on_worker, ctxs))
