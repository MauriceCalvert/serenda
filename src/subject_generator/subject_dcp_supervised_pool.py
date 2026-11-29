"""A process pool that cannot stall: one fresh spawned process per unit, and a watchdog over every one of them.

`concurrent.futures.ProcessPoolExecutor` with `max_tasks_per_child=1` spawns a process per unit and, on Python 3.14
under Windows, can lose the wakeup that tells the parent a result is in: a 256-unit sweep finished all its work and then
waited forever. This pool has no executor machinery to lose a wakeup. The parent polls each worker's pipe AND its process
handle (`subject_dcp_pool_runs`), so a result, a death and a silence each end a unit:
  * a result, or the task's exception, resolves the unit's Future;
  * a worker that exits without a result, or says nothing for UNIT_TIMEOUT_SECONDS after its task started, is killed and
    re-run up to LOST_RETRIES times, then fails its Future with `WorkerLost` (a BrokenProcessPool, which the sweep's
    callers already retry);
  * a fault in the watchdog itself fails every waiting Future instead of leaving it waiting.
The interface is the executor's (`with pool: pool.submit(fn, ...)` -> Future), so callers keep their shape."""
import logging
import multiprocessing
import threading
import time
from collections import deque
from collections.abc import Callable
from concurrent.futures import Future
from multiprocessing.connection import wait
from pathlib import Path

from subject_generator.subject_dcp_pool_runs import Run, Unit, WorkerLost, deliver, fail_all, outcome, retire, start
from subject_generator.subject_dcp_worker_channel import Message

UNIT_TIMEOUT_SECONDS: int = 3600
LOST_RETRIES: int = 2
_POLL_SECONDS: float = 0.25
_logger: logging.Logger = logging.getLogger("dcp_subject_search")



class SupervisedPool:
    def __init__(self, *, workers: int, log_file: Path | None,
                 unit_timeout: float = UNIT_TIMEOUT_SECONDS, lost_retries: int = LOST_RETRIES) -> None:
        assert workers >= 1, f"a pool needs a positive worker count, got {workers}"
        assert unit_timeout > 0 and lost_retries >= 0, "a pool needs a positive timeout and a non-negative retry count"
        self._workers, self._log_file, self._timeout, self._retries = workers, log_file, unit_timeout, lost_retries
        self._queue: deque[Unit] = deque()
        self._lock = threading.Lock()
        self._closing, self._abort = threading.Event(), threading.Event()
        self._context = multiprocessing.get_context("spawn")
        self._thread = threading.Thread(target=self._supervise, name="dcp-supervisor", daemon=True)
        self._thread.start()

    def submit(self, task: Callable[..., object], *args: object, **kwargs: object) -> Future:
        assert not self._closing.is_set(), "this pool is closed to new units"
        unit = Unit(Future(), task, args, kwargs)
        with self._lock:
            self._queue.append(unit)
        return unit.future

    def __enter__(self) -> "SupervisedPool":
        return self

    def __exit__(self, kind: object, value: object, trace: object) -> None:
        if kind is not None:
            self._abort.set()
        self._closing.set()
        self._thread.join()

    def _supervise(self) -> None:
        running: list[Run] = []
        try:  # lawcheck: L001 the watchdog must outlive a fault in itself: every waiting Future is failed, not left waiting
            while self._step(running):
                pass
        except BaseException as fault:
            _logger.exception("the pool supervisor failed; failing every unit still waiting")
            self._fail_all(running, WorkerLost(f"the pool supervisor failed: {fault!r}"))

    def _step(self, running: list[Run]) -> bool:
        if self._abort.is_set():
            self._fail_all(running, WorkerLost("the pool was aborted"))
            return False
        self._launch(running)
        if not running:
            if self._closing.is_set() and not self._queue:
                return False
            time.sleep(_POLL_SECONDS)
            return True
        wait([*(run.conn for run in running), *(run.process.sentinel for run in running)], timeout=_POLL_SECONDS)
        for run in list(running):
            message = outcome(run, self._timeout)
            if message is not None:
                running.remove(run)
                retire(run)
                self._resolve(run.unit, message)
        return True

    def _launch(self, running: list[Run]) -> None:
        while len(running) < self._workers:
            with self._lock:
                unit = self._queue.popleft() if self._queue else None
            if unit is None:
                return
            if unit.attempts == 0 and not unit.future.set_running_or_notify_cancel():
                continue
            started = start(self._context, unit, self._log_file)
            if isinstance(started, Run):
                running.append(started)
            else:
                self._resolve(unit, started)

    def _resolve(self, unit: Unit, message: Message) -> None:
        if not deliver(unit, message, self._retries):
            return
        _logger.warning("worker lost (%s); running the unit again, attempt %d of %d",
                        message[1], unit.attempts + 1, self._retries + 1)
        with self._lock:
            self._queue.appendleft(unit)

    def _fail_all(self, running: list[Run], error: WorkerLost) -> None:
        with self._lock:
            waiting, self._queue = list(self._queue), deque()
        fail_all(running, waiting, error)
