"""Shared worker lifecycle for both subject-search stages."""
from collections.abc import Callable
from concurrent.futures import Future
from pathlib import Path

from subject_generator.subject_dcp_supervised_pool import SupervisedPool


def new_worker_pool(*, workers: int, log_file: Path | None) -> SupervisedPool:
    """The sweep's process pool: a FRESH process per unit, supervised (`subject_dcp_supervised_pool`). Recycling
    after every unit matters because a unit's solves give it a heavy footprint (hundreds of pairs + cell tables)
    that Python does not return to the OS, so a persistent worker's RSS climbs unit after unit until the workers
    exhaust RAM (the MemoryError cascade that halved a full sweep ~unit 33). Supervising matters because the
    standard executor's per-unit recycling can stall the parent forever after the last result (2026-11-29)."""
    return SupervisedPool(workers=max(1, workers), log_file=log_file)


def submit_unit(pool: SupervisedPool, task: Callable, *args: object, **kwargs: object) -> Future:
    return pool.submit(task, *args, **kwargs)
