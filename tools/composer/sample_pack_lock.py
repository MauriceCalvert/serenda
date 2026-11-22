"""Serialize sample builds across the web server and REAPER worker."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
import errno
import os
from pathlib import Path
from time import monotonic, sleep
from typing import BinaryIO

_WAIT_SECONDS = 1800
_POLL_SECONDS = 0.25


def _acquire(handle: BinaryIO, waiting: Callable[[], None]) -> None:
    if os.name != "nt":
        from fcntl import LOCK_EX, flock
        flock(handle.fileno(), LOCK_EX)
        return
    from msvcrt import LK_NBLCK, locking
    deadline = monotonic() + _WAIT_SECONDS
    notified = False
    while monotonic() < deadline:
        try:  # lawcheck: L001 Windows reports a busy byte-range lock as OSError
            locking(handle.fileno(), LK_NBLCK, 1)
            return
        except OSError as error:
            assert error.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK), (
                f"Could not lock the local sample cache: {error}")
        if not notified:
            waiting()
            notified = True
        sleep(_POLL_SECONDS)
    assert False, "Sample preparation is still busy. Let the active build finish, then retry."


@contextmanager
def sample_pack_lock(cache: Path, key: str, waiting: Callable[[], None]) -> Iterator[None]:
    folder = cache / "locks"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{key}.lock").open("a+b") as handle:
        handle.seek(0)
        _acquire(handle, waiting)
        yield
