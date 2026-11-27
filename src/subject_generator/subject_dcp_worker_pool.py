"""Shared worker lifecycle for both subject-search stages."""
from collections.abc import Callable
from concurrent.futures import Future, ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

from subject_generator.subject_dcp_pool import configure_logging


def _worker_log_init(log_file: Path | None) -> None:
    """Process-pool initializer: mirror the parent's logging config so worker
    progress lines reach the console and the --log-file too. (Positional
    parameter: ProcessPoolExecutor initargs is positional by mechanism.)"""
    configure_logging(log_file=log_file)


def new_worker_pool(*, workers: int, log_file: Path | None) -> ProcessPoolExecutor:
    """The sweep's process pool. RECYCLE each worker after every unit (max_tasks_per_child=1):
    a unit's solves give it a heavy footprint (hundreds of pairs + cell tables) that Python
    does not return to the OS, so a PERSISTENT worker's RSS climbs unit after unit until 8
    workers at their high-water mark exhaust RAM (the MemoryError + BrokenProcessPool cascade
    that halved a full sweep ~unit 33). A fresh process per unit resets RSS to baseline, so
    peak = workers x one unit, which fits. Requires Python 3.11+."""
    return ProcessPoolExecutor(
        max_workers=max(1, workers),
        initializer=_worker_log_init, initargs=(log_file,),
        max_tasks_per_child=1,
    )


def submit_unit(pool: ProcessPoolExecutor, task: Callable, *args: object, **kwargs: object) -> Future:
    """Record a submit-time pool failure just like a run-time job failure."""
    try:  # lawcheck: L001 a worker exit can break the pool during submission of an independent unit
        return pool.submit(task, *args, **kwargs)
    except BrokenProcessPool as exc:
        pending: Future = Future()
        pending.set_exception(exc)
        return pending
