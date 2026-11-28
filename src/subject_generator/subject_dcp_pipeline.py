"""Overlap unmetered search and frame certification within one process budget."""
import logging
from collections import deque
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass, field
from pathlib import Path

from subject_generator.subject_dcp_pipeline_order import FrameOrder, FrameUnit, MappedJob, stage_one_key
from subject_generator.subject_dcp_pool import UnitResult
from subject_generator.subject_dcp_progress import ProgressMeter
from subject_generator.subject_dcp_stage_one import StageOneKey, retry_stage_one, search_stage_one
from subject_generator.subject_dcp_stream import (
    SWEEP_PROGRESS_INTERVAL, Progress, PoolOutcome, pool_outcome, pool_totals, retry_outcomes, extend_pool,
)
from subject_generator.subject_dcp_worker_pool import new_worker_pool, submit_unit

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
Task = Callable[..., UnitResult]
UnitId = tuple[str, int, int]


# L022-exempt: parent-only scheduling state consumed and updated by the executor loop.
@dataclass
class _Schedule:
    order: FrameOrder
    pending_search: deque[StageOneKey]
    task: Task
    workers: int
    checkpoints: Path | None
    min_notes: int
    progress: Progress
    meter: ProgressMeter
    outcomes: list[PoolOutcome] = field(default_factory=list)
    delayed: list[StageOneKey] = field(default_factory=list)
    pending: dict[Future, StageOneKey | MappedJob] = field(default_factory=dict)
    broken: bool = False
    started_solving: bool = False

    def submit(self, pool: ProcessPoolExecutor) -> None:
        while (len(self.pending) < self.workers and not self.broken
               and (self.order.ready or self.pending_search)):
            if self.order.ready:
                job = self.order.ready.popleft()
                if not self.started_solving:
                    _logger.debug("Stage 2: starting certification on ready Stage 1 units")
                    self.started_solving = True
                self.pending[submit_unit(pool, self.task, *job)] = job
                continue
            key = self.pending_search.popleft()
            home, opening, seed = key
            future = submit_unit(pool, search_stage_one, key=home, opening=opening, seed=seed,
                                 checkpoints=self.checkpoints, min_notes=self.min_notes)
            self.pending[future] = key

    def collect(self, future: Future) -> None:
        job = self.pending.pop(future)
        self.broken |= isinstance(future.exception(), BrokenProcessPool)
        if len(job) == 3:
            self.collect_search(future, job)
            return
        seed, unit = job
        self.outcomes.append(pool_outcome(future=future, unit=(unit[0], unit[1], seed), seed=seed, arg=unit))
        self.meter.update()
        if len(self.outcomes) == 1 or len(self.outcomes) % SWEEP_PROGRESS_INTERVAL == 0:
            self.progress(*pool_totals(self.outcomes))

    def collect_search(self, future: Future, key: StageOneKey) -> None:
        fault = future.exception()
        if fault is None:
            self.order.cache[key] = future.result()
            return
        _logger.error("Stage 1 unit %s failed (%s: %s); continuing", key, type(fault).__name__, fault)
        self.delayed.append(key)


def _overlap(schedule: _Schedule, *, log_file: Path | None) -> None:
    schedule.order.release_ready()
    if not (schedule.order.ready or schedule.pending_search):
        return
    with new_worker_pool(workers=schedule.workers, log_file=log_file) as pool:
        schedule.submit(pool)
        while schedule.pending:
            done, _ = wait(schedule.pending, return_when=FIRST_COMPLETED)
            for future in done:
                schedule.collect(future)
            schedule.order.release_ready()
            schedule.submit(pool)


def run_pipeline(*, jobs: list[FrameUnit], order: FrameOrder, task: Task,
                 workers: int, log_file: Path | None, on_progress: Progress,
                 checkpoints: Path | None, min_notes: int
                 ) -> tuple[int, list[UnitId], list[UnitId]]:
    order.add_jobs(jobs)
    missing = deque(dict.fromkeys(stage_one_key(job) for job in jobs if stage_one_key(job) not in order.cache))
    if missing:
        _logger.info("Stage 1: searching %d unmetered units with a shared %d-worker budget", len(missing), workers)
    schedule = _Schedule(order, missing, task, workers, checkpoints, min_notes, on_progress,
                         ProgressMeter(total=len(jobs), desc="DCP sweep"))
    _overlap(schedule, log_file=log_file)
    schedule.meter.close()
    retry_stage_one(failed=schedule.delayed, unstarted=list(schedule.pending_search), cache=order.cache,
                    workers=workers, log_file=log_file, checkpoints=checkpoints, min_notes=min_notes)
    order.release_ready()
    outcomes = retry_outcomes(schedule.outcomes, task=task, workers=workers, log_file=log_file)
    count, complete, failures = pool_totals(outcomes)
    starved = [result.unit for result in outcomes if result.starved]
    if order.ready:
        count, complete, failures, starved = extend_pool(
            list(order.ready), task=task, workers=workers, log_file=log_file, on_progress=on_progress,
            prefix=(count, complete, failures, starved))
    blocked = order.blocked()
    if blocked:
        _logger.warning("Could not map %d units because Stage 1 was incomplete in their key and opening", len(blocked))
    on_progress(count, complete, [*blocked, *failures])
    return count, [*blocked, *failures], starved
