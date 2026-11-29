"""The pipe between a supervised worker and the parent: what a worker says, and how the parent reads it."""
import time
from multiprocessing.connection import Connection
from pathlib import Path
from collections.abc import Callable

from subject_generator.subject_dcp_pool import configure_logging

STARTED: str = "started"
VALUE: str = "value"
FAULT: str = "fault"
LOST: str = "lost"
Message = tuple[str, object]


def _send(conn: Connection, message: Message) -> None:
    try:  # lawcheck: L001 pickle signals an unsendable result only by raising; the parent must still hear an outcome
        conn.send(message)
    except Exception as unsendable:
        conn.send((FAULT, RuntimeError(f"the unit's outcome could not cross the process boundary: {unsendable!r}")))


def run_child(conn: Connection, log_file: Path | None, task: Callable[..., object],
              args: tuple[object, ...], kwargs: dict[str, object]) -> None:
    """The spawned process's whole life: say it started, run the one task, say what happened, exit."""
    configure_logging(log_file=log_file)
    conn.send((STARTED, None))
    try:  # lawcheck: L001 a task's exception is the unit's outcome: it crosses the pipe to become the parent's Future's
        message: Message = (VALUE, task(*args, **kwargs))
    except BaseException as fault:
        message = (FAULT, fault)
    _send(conn, message)
    conn.close()


def receive(conn: Connection) -> tuple[Message | None, float | None]:
    """Everything the worker has said so far: its final message (None while it is still working) and the time its
    task started (None if it has not said so). A broken or unreadable pipe is a LOST message, never an exception."""
    started: float | None = None
    while True:
        try:  # lawcheck: L001 a worker that died signals only by EOF or a broken pipe, on poll as on read
            if not conn.poll(0):
                return None, started
            kind, payload = conn.recv()
        except Exception as unreadable:
            return (LOST, f"the worker's pipe could not be read ({type(unreadable).__name__}: {unreadable})"), started
        if kind != STARTED:
            return (kind, payload), started
        started = time.monotonic()
