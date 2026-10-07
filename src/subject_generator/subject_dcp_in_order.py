"""Independent DCP tasks on a process pool, gathered in INDEX order (A008 shell).

The `.mid` import's skeletons and its CS2 rows are independent solves, so they run on the
operator's worker count; gathering them in index order makes the ranking byte-identical to the
serial run whatever the count. Split from `subject_dcp_stream` (the sweep's streaming pool) under
M008.
"""
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from typing import TypeVar

from subject_generator.subject_dcp_pool import configure_logging

_T = TypeVar("_T")


def _worker_init() -> None:
    """Process-pool initializer: the parent's console logging, quieted as a sweep worker's is."""
    configure_logging(log_file=None)


def in_order(*, task: Callable[[int], _T], count: int, workers: int) -> Iterator[_T]:
    """task(0) .. task(count - 1), yielded in INDEX order whatever finishes first, so a caller
    gathering them reproduces its serial run. Independent tasks run on min(workers, count)
    processes, each recycled after one task (a solve's footprint is not returned to the OS, the
    reason `subject_dcp_stream.run_pool` recycles too); one worker or one task runs in-process,
    where a test's monkeypatch still reaches it. *task* must pickle: a module-level function, or a
    functools.partial of one."""
    assert workers >= 1, f"workers must be a positive process count, got {workers}"
    processes: int = max(1, min(workers, count))
    if processes == 1:
        yield from map(task, range(count))
        return
    with ProcessPoolExecutor(
        max_workers=processes, initializer=_worker_init, max_tasks_per_child=1,
    ) as pool:
        yield from pool.map(task, range(count))
