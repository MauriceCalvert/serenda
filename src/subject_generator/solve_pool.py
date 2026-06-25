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
one-over-the-cores (the two searches never overlap: the continuation generator
is paused at each yield while the per-candidate countersubject search runs). A
multi-seed batch (``compose_cli``'s ProcessPool) sets ``SERENDA_CS_SOLVE_WORKERS``
lower so the per-process pools do not oversubscribe the shared machine.
"""

import os
import threading
from concurrent.futures import ThreadPoolExecutor

from subject_generator.solver import SolverContext, solve_pitch_sequence

# Default one worker per core; the env override lets a multi-seed batch divide
# the cores across its seed-processes (see compose_cli). The name keeps the
# historical ``CS`` spelling -- it is the same knob compose_cli already sets.
SOLVE_WORKERS: int = max(
    1, int(os.environ.get("SERENDA_CS_SOLVE_WORKERS", os.cpu_count() or 1))
)

_pool: ThreadPoolExecutor | None = None
_pool_lock: threading.Lock = threading.Lock()


def _pool_get() -> ThreadPoolExecutor:
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                _pool = ThreadPoolExecutor(
                    max_workers=SOLVE_WORKERS, thread_name_prefix="solve",
                )
    return _pool


def solve_batch(
    ctxs: list[SolverContext],
) -> list[tuple[list[int], list[int]] | None]:
    """Solve every context, in parallel, returning solutions in INPUT order.

    Byte-identical to ``[solve_pitch_sequence(ctx=c) for c in ctxs]``: each solve
    is independent and deterministic-time-bounded (#0020), so concurrency cannot
    change any incumbent -- only the wall-clock falls. A single context skips the
    pool (no thread hand-off); an empty list returns ``[]``."""
    if not ctxs:
        return []
    if len(ctxs) == 1:
        return [solve_pitch_sequence(ctx=ctxs[0])]
    pool: ThreadPoolExecutor = _pool_get()
    return list(pool.map(lambda c: solve_pitch_sequence(ctx=c), ctxs))
