"""One supervised worker's life as the parent sees it: start it, read what it has said, and put it down."""
import time
from collections.abc import Callable
from concurrent.futures import Future
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from multiprocessing.connection import Connection
from multiprocessing.context import SpawnContext
from multiprocessing.process import BaseProcess
from pathlib import Path

from subject_generator.subject_dcp_worker_channel import FAULT, LOST, VALUE, Message, receive, run_child

_REAP_SECONDS: float = 5.0


class WorkerLost(BrokenProcessPool):
    """A unit's worker died or went silent, on every attempt, without delivering a result."""


# L022-exempt: parent-only scheduling state, touched by the supervisor thread alone.
@dataclass
class Unit:
    future: Future
    task: Callable[..., object]
    args: tuple[object, ...]
    kwargs: dict[str, object]
    attempts: int = 0


# L022-exempt: parent-only scheduling state, touched by the supervisor thread alone.
@dataclass
class Run:
    unit: Unit
    process: BaseProcess
    conn: Connection
    send: Connection   # the worker's end, held open until it reports STARTED (see `start`)
    clock: float


def start(context: SpawnContext, unit: Unit, log_file: Path | None) -> Run | Message:
    """A running worker for the unit, or the LOST / FAULT message that says why none could be made. The parent keeps
    its copy of the worker's pipe end open: on Windows the spawned child duplicates that handle FROM the parent while
    it starts up, so closing it at once makes the child die ("access denied") before it runs anything."""
    recv, send = context.Pipe(duplex=False)
    process = context.Process(target=run_child, daemon=True,
                              args=(send, log_file, unit.task, unit.args, unit.kwargs))
    try:  # lawcheck: L001 spawning signals a resource failure or an unpicklable task only by raising
        process.start()
    except OSError as exhausted:
        recv.close(), send.close()
        return LOST, f"the worker could not start ({exhausted})"
    except Exception as unpicklable:
        recv.close(), send.close()
        return FAULT, unpicklable
    return Run(unit, process, recv, send, time.monotonic())


def outcome(run: Run, timeout: float) -> Message | None:
    """The run's final message, or LOST when it died or went silent; None while it is simply working."""
    dead = not run.process.is_alive()
    message, started = receive(run.conn)
    if started is not None:
        run.clock = started
        run.send.close()   # the child holds its own copy now
    if message is not None and message[0] == LOST:
        run.process.join(_REAP_SECONDS)   # a broken pipe means the worker is going; learn how it went
        dead = not run.process.is_alive()
    if dead and (message is None or message[0] == LOST):
        return LOST, f"the worker exited (code {run.process.exitcode}) without a result"
    if message is None and time.monotonic() - run.clock > timeout:
        run.process.kill()
        return LOST, f"the worker gave no result within {timeout:g} s of starting its task"
    return message


def retire(run: Run) -> None:
    run.conn.close()
    run.send.close()
    run.process.join(_REAP_SECONDS)
    if run.process.is_alive():
        run.process.kill()
        run.process.join()
    run.process.close()


def deliver(unit: Unit, message: Message, retries: int) -> bool:
    """Settle the unit's Future from the worker's message; True when a LOST unit has attempts left and must run again."""
    kind, payload = message
    if kind == VALUE:
        unit.future.set_result(payload)
    elif kind == FAULT:
        unit.future.set_exception(payload)
    elif unit.attempts < retries:
        unit.attempts += 1
        return True
    else:
        unit.future.set_exception(WorkerLost(f"{payload}; gave up after {retries + 1} attempts"))
    return False


def fail_all(running: list[Run], waiting: list[Unit], error: WorkerLost) -> None:
    """Kill every running worker and fail every unit, running or still waiting, with *error*."""
    for run in running:
        run.process.kill()
        retire(run)
        run.unit.future.set_exception(error)
    running.clear()
    for unit in waiting:
        if unit.attempts > 0 or unit.future.set_running_or_notify_cancel():
            unit.future.set_exception(error)
