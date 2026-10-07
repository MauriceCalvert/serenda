"""The DCP sweep's streaming process pool: run every unit, record each as it completes, rewrite
the durable manifest at a cadence, re-run once every unit a MemoryError killed, and settle the
crashed units at the end. Split from subject_dcp_pool (the per-unit tasks and logging setup)
under M008; the 2-voice orchestrator (subject_dcp_run) and the layered 3-voice sweep
(subject_dcp_layered) stream through run_pool alike. A008/A009: the imperative shell.
"""
import logging
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from subject_generator.subject_dcp_pool import capability_counts, configure_logging
from subject_generator.subject_dcp_progress import ProgressMeter
from subject_generator.subject_dcp_result_rank import rank_results
from subject_generator.subject_dcp_search import DcpSubjectResult

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

# The durable manifest is re-ranked and rewritten every this-many completed units, not
# per unit: the accumulated survivor set grows to hundreds of rows, so a per-unit rank +
# whole-file rewrite is quadratic in the unit count. The killed-run record a run keeps
# survives at this granularity; the final rewrite always covers the full set.
_REWRITE_EVERY: int = 25

_UnitResult = tuple[int, list[DcpSubjectResult]]
_Unit = tuple[str, int, int]   # (mode, opening_degree, seed): a sweep unit's identity
_Rewrite = Callable[[list[DcpSubjectResult], int, list[_Unit], list[_Unit]], None]


@dataclass(frozen=True)
class _Outcome:
    """One unit's run: its identity, what re-submits it (seed, unit_arg), and either its
    failure or its collected-pair count and survivors."""
    unit: _Unit
    seed: int
    unit_arg: object
    failure: BaseException | None
    n_collected: int
    results: tuple[DcpSubjectResult, ...]

    @property
    def starved(self) -> bool:
        """A MemoryError killed it: the machine's state, not a fault in the unit."""
        return isinstance(self.failure, MemoryError)


def _worker_log_init(log_file: Path | None) -> None:
    """Process-pool initializer: mirror the parent's logging config so worker
    progress lines reach the console and the --log-file too. (Positional
    parameter: ProcessPoolExecutor initargs is positional by mechanism.)"""
    configure_logging(log_file=log_file)


def _new_pool(*, workers: int, log_file: Path | None) -> ProcessPoolExecutor:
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


def _outcome(*, future, unit: _Unit, seed: int, unit_arg: object) -> _Outcome:
    """Record one completed unit. A worker crash records its exception with no survivors --
    read via future.exception() (no try/except, L001) and logged, NEVER silently counted as a
    clean empty unit."""
    failure: BaseException | None = future.exception()
    if failure is not None:
        _logger.error("unit %s FAILED (%s: %s); continuing",
                      unit, type(failure).__name__, failure)
        return _Outcome(unit=unit, seed=seed, unit_arg=unit_arg, failure=failure,
                        n_collected=0, results=())
    n_collected, results = future.result()
    return _Outcome(unit=unit, seed=seed, unit_arg=unit_arg, failure=None,
                    n_collected=n_collected, results=tuple(results))


def _totals(outcomes: list[_Outcome]) -> tuple[int, list[DcpSubjectResult], list[_Unit], list[_Unit]]:
    """(pairs_collected, ranked survivors, completed_units, failed_units) over *outcomes*."""
    done: list[_Outcome] = [o for o in outcomes if o.failure is None]
    ranked: list[DcpSubjectResult] = rank_results(results=[r for o in done for r in o.results])
    return (sum(o.n_collected for o in done), ranked, [o.unit for o in done],
            [o.unit for o in outcomes if o.failure is not None])


def _rewrite(outcomes: list[_Outcome], rewrite_manifest: _Rewrite) -> list[DcpSubjectResult]:
    pairs_collected, ranked, completed_units, failed_units = _totals(outcomes)
    rewrite_manifest(ranked, pairs_collected, completed_units, failed_units)
    return ranked


def _retry_starved(
    *, starved: list[_Outcome], task: Callable[..., _UnitResult], workers: int,
    log_file: Path | None,
) -> list[_Outcome]:
    """Re-run, ONCE, every unit a MemoryError killed, on a fresh pool after the sweep's own
    pool has drained; returns each one's new outcome. A unit is a pure function of its (seed,
    unit_arg), so the re-run computes exactly the result the starved run would have: this
    recovers the unit, it substitutes nothing. A MemoryError is the MACHINE's state at that
    moment (the 16-worker 2-bar sweep of 2026-10-06 lost 3 of 400 units to it, two in the same
    second, and failed its 11.6-hour step on them), so it is the one failure re-run; any other
    exception is a fault in the unit and is not."""
    _logger.warning("re-running %d unit(s) a MemoryError killed, once, on a drained pool: %s",
                    len(starved), sorted(o.unit for o in starved))
    with _new_pool(workers=min(len(starved), workers), log_file=log_file) as pool:
        fut_to_unit: dict = {pool.submit(task, o.seed, o.unit_arg): o for o in starved}
        rerun: list[_Outcome] = [
            _outcome(future=f, unit=fut_to_unit[f].unit, seed=fut_to_unit[f].seed,
                     unit_arg=fut_to_unit[f].unit_arg)
            for f in as_completed(fut_to_unit)]
    _logger.info("re-run recovered %d of %d unit(s)",
                 sum(1 for o in rerun if o.failure is None), len(rerun))
    return rerun


def run_pool(
    *, seeds: list[int],
    unit_args: list[object],
    unit_id: Callable[[int, object], _Unit],
    task: Callable[..., _UnitResult], workers: int, log_file: Path | None,
    rewrite_manifest: _Rewrite,
) -> tuple[int, list[DcpSubjectResult], list[_Unit], list[_Unit], list[_Unit]]:
    """Stream units on a process pool: as each completes it is recorded, and every
    _REWRITE_EVERY units the accumulated survivors are re-ranked and
    *rewrite_manifest(ranked, pairs_collected, completed_units, failed_units)* called, so output
    is durable and visible during the long run. Per-unit fault isolation via future.exception()
    (L001) -- a crashed unit is recorded in *failed_units*, not swallowed as a clean empty.
    *unit_id(seed, unit_arg)* names each unit as its (mode, opening_degree, seed) identity for
    the truthful manifest header; a *unit_arg* is otherwise opaque to the pool -- the (mode,
    opening_degree, skeleton) tuple of the 2-voice search (search_one), or a committed survivor
    row of the 3-voice layered sweep (layer_one). A unit a MemoryError killed is re-run once
    after the pool drains (_retry_starved) and, recovered, moves from *failed_units* to
    *completed_units* before a final rewrite. Returns (pairs_collected, ranked survivors,
    completed_units, failed_units, starved_units), where starved_units are the failed units a
    MemoryError killed on both runs (settle_failed_units)."""
    outcomes: list[_Outcome] = []
    total: int = len(seeds)
    meter: ProgressMeter = ProgressMeter(total=total, desc="DCP sweep")
    milestone: int = max(1, total // 20)   # ~5% steps for the detached --log-file view
    with _new_pool(workers=workers, log_file=log_file) as pool:
        fut_to_unit: dict = {
            pool.submit(task, s, ua): (unit_id(s, ua), s, ua) for s, ua in zip(seeds, unit_args)
        }
        # (invertible, tenth, twelfth, stretto) from the last rewrite -- the meter postfix
        # and the milestone log carry these between rewrites (cosmetic; the final rewrite at
        # done == total always refreshes them).
        last_counts: tuple[int, int, int, int] = (0, 0, 0, 0)
        for done, future in enumerate(as_completed(fut_to_unit), start=1):
            unit, seed, unit_arg = fut_to_unit[future]
            outcomes.append(_outcome(future=future, unit=unit, seed=seed, unit_arg=unit_arg))
            if done % _REWRITE_EVERY == 0 or done == total:
                ranked: list[DcpSubjectResult] = _rewrite(outcomes, rewrite_manifest)
                last_counts = (len(ranked), *capability_counts(ranked))  # inv,10th,12th,str
            meter.update(postfix="inv={} 10th={} 12th={} str={}".format(*last_counts))
            # On a TTY the bar is the meter; detached, log a milestone every ~5% so a
            # watched --log-file still shows progress without one line per unit.
            if not meter.on and (done % milestone == 0 or done == total):
                _logger.info("progress: %d/%d units done, %d invertible "
                             "(%d @tenth, %d @twelfth, %d stretto)", done, total, *last_counts)
    meter.close()
    starved: list[_Outcome] = [o for o in outcomes if o.starved]
    if starved:
        outcomes = [o for o in outcomes if not o.starved] + _retry_starved(
            starved=starved, task=task, workers=workers, log_file=log_file)
        _rewrite(outcomes, rewrite_manifest)
    return (*_totals(outcomes), [o.unit for o in outcomes if o.starved])


def settle_failed_units(*, failed_units: list[_Unit], starved_units: list[_Unit], what: str) -> None:
    """The sweep's verdict on its crashed units, called once the partial results are written.
    A unit a MemoryError killed on its run AND its re-run (*starved_units*) is the machine's
    state, not a fault (operator ruling 2026-10-07: "these occasional memory errors are
    inevitable"): it is logged here, at the end, and the manifest's failed_units records it, but
    the sweep completes. Any OTHER crash is a fault in the unit: the exit is non-zero."""
    if starved_units:
        _logger.warning(
            "%d %s unit(s) a MemoryError killed twice are MISSING from this sweep: %s -- recorded "
            "in the manifest's failed_units; the sweep completes without them",
            len(starved_units), what, sorted(starved_units))
    faulted: list[_Unit] = sorted(set(failed_units) - set(starved_units))
    assert not faulted, (
        f"{len(faulted)} {what} unit(s) crashed: {faulted} -- see the manifest's failed_units "
        f"and the log. Re-run the sweep (or those units); the exit is non-zero."
    )
