"""Stream the sweep's worker outcomes and retry interrupted units once."""
import logging
from collections.abc import Callable
from concurrent.futures import Future, as_completed
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from pathlib import Path

from subject_generator.subject_dcp_pool import MappedUnit, UnitResult
from subject_generator.subject_dcp_progress import ProgressMeter
from subject_generator.subject_dcp_worker_pool import new_worker_pool, submit_unit

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
SWEEP_PROGRESS_INTERVAL: int = 25
_Unit = tuple[str, int, int]
_Task = Callable[..., UnitResult]
Progress = Callable[[int, list[_Unit], list[_Unit]], None]


@dataclass(frozen=True)
class PoolOutcome:
    unit: _Unit
    seed: int
    arg: object
    failure: BaseException | None
    pairs: int

    @property
    def recoverable(self) -> bool:
        return isinstance(self.failure, (MemoryError, BrokenProcessPool))

    @property
    def starved(self) -> bool:
        return isinstance(self.failure, MemoryError)


def pool_outcome(*, future: Future, unit: _Unit, seed: int, arg: object) -> PoolOutcome:
    failure = future.exception()
    if failure is not None:
        _logger.error("unit %s FAILED (%s: %s); continuing", unit, type(failure).__name__, failure)
        return PoolOutcome(unit, seed, arg, failure, 0)
    pairs, _ = future.result()
    return PoolOutcome(unit, seed, arg, None, pairs)


def pool_totals(outcomes: list[PoolOutcome]) -> tuple[int, list[_Unit], list[_Unit]]:
    return (sum(o.pairs for o in outcomes),
            [o.unit for o in outcomes if o.failure is None],
            [o.unit for o in outcomes if o.failure is not None])


def _retry_batch(*, units: list[PoolOutcome], task: _Task, workers: int, log_file: Path | None) -> list[PoolOutcome]:
    _logger.warning("retrying %d units after worker or memory failure", len(units))
    with new_worker_pool(workers=min(len(units), workers), log_file=log_file) as pool:
        submitted = {submit_unit(pool, task, item.seed, item.arg): item for item in units}
        return [pool_outcome(future=f, unit=submitted[f].unit, seed=submitted[f].seed, arg=submitted[f].arg)
                for f in as_completed(submitted)]


def _retry_interrupted(interrupted: list[PoolOutcome], *, task: _Task,
                       workers: int, log_file: Path | None) -> list[PoolOutcome]:
    memory = [outcome for outcome in interrupted if outcome.starved]
    recovered = _retry_batch(units=memory, task=task, workers=workers, log_file=log_file) if memory else []
    for outcome in interrupted:
        if not outcome.starved:
            recovered.extend(_retry_batch(units=[outcome], task=task, workers=1, log_file=log_file))
    return recovered


def run_pool(
    *, seeds: list[int], unit_args: list[object], unit_id: Callable[[int, object], _Unit],
    task: _Task, workers: int, log_file: Path | None, on_progress: Progress,
) -> tuple[int, list[_Unit], list[_Unit], list[_Unit]]:
    """Workers persist candidate results; the parent records unit-level progress."""
    assert len(seeds) == len(unit_args), "provide one seed per unit"
    outcomes: list[PoolOutcome] = []
    total = len(seeds)
    meter = ProgressMeter(total=total, desc="DCP sweep")
    milestone = max(1, total // 20)
    with new_worker_pool(workers=min(workers, total), log_file=log_file) as pool:
        submitted = {submit_unit(pool, task, s, arg): (unit_id(s, arg), s, arg)
                     for s, arg in zip(seeds, unit_args)}
        for done, future in enumerate(as_completed(submitted), start=1):
            unit, seed, arg = submitted[future]
            outcomes.append(pool_outcome(future=future, unit=unit, seed=seed, arg=arg))
            if done % SWEEP_PROGRESS_INTERVAL == 0 or done == total:
                on_progress(*pool_totals(outcomes))
            meter.update(postfix="")
            if not meter.on and (done % milestone == 0 or done == total):
                _logger.info("progress: %d/%d units done", done, total)
    meter.close()
    outcomes = retry_outcomes(outcomes, task=task, workers=workers, log_file=log_file)
    on_progress(*pool_totals(outcomes))
    return (*pool_totals(outcomes), [o.unit for o in outcomes if o.starved])


def retry_outcomes(outcomes: list[PoolOutcome], *, task: _Task,
                   workers: int, log_file: Path | None) -> list[PoolOutcome]:
    interrupted = [outcome for outcome in outcomes if outcome.recoverable]
    if not interrupted:
        return outcomes
    return [*(outcome for outcome in outcomes if not outcome.recoverable),
            *_retry_interrupted(interrupted, task=task, workers=workers, log_file=log_file)]


def extend_pool(jobs: list[tuple[int, MappedUnit]], *, task: _Task, workers: int, log_file: Path | None,
                on_progress: Progress, prefix: tuple[int, list[_Unit], list[_Unit], list[_Unit]]
                ) -> tuple[int, list[_Unit], list[_Unit], list[_Unit]]:
    pairs, complete, failed, starved = prefix
    seeds, units = zip(*jobs, strict=True)

    def report(count: int, done: list[_Unit], failures: list[_Unit]) -> None:
        on_progress(pairs + count, [*complete, *done], [*failed, *failures])

    count, done, failures, memory = run_pool(
        seeds=list(seeds), unit_args=list(units), unit_id=lambda seed, unit: (unit[0], unit[1], seed),
        task=task, workers=workers, log_file=log_file, on_progress=report)
    return pairs + count, [*complete, *done], [*failed, *failures], [*starved, *memory]


def settle_failed_units(*, failed_units: list[_Unit], starved_units: list[_Unit], what: str) -> None:
    """Report incomplete units after the independent work has had a chance to finish."""
    if starved_units:
        _logger.warning("%d %s unit(s) ran out of memory twice: %s; resume to retry them",
                        len(starved_units), what, sorted(starved_units))
    faulted = sorted(set(failed_units) - set(starved_units))
    assert not faulted, f"{len(faulted)} {what} unit(s) failed: {faulted}; see the log and resume"
