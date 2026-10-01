r"""The MACHINE LOCK: one lock for heavy jobs, shared by every session and every worktree of this repo.

WHY. This machine has 32 GB and no pagefile, so its commit limit is its RAM, and one 32-worker job (the hardwired
count, `workflow/way_of_working.md` "Use every core") is what it holds. Two at once die of it: on 2026-09-30 a Q1
beside another session's job lost 23 composes to MemoryError and one hung 70 minutes. Sessions used to count python
processes and free memory by hand before each such job; one missed check killed a run. Now a heavy job QUEUES.

HOW. `heavy_job(label)` (a context manager) blocks until it holds the OS file lock `machine_lock_file` keeps in the
repo's common git dir -- released by the OS when its holder dies, so never stale -- and names itself in the lock's
sidecar (label, pid, worktree, start time, command). A waiter prints that record every `REPORT_S`.

INHERITED. A heavy job's own children run inside it: Q1 holds the lock while its items run `compose.py --workers
N`, and a `run`-wrapped command may itself be a batch. The holder exports its pid in `HELD_ENV`; a process that pid
is an ancestor of (or is) runs without taking the lock again. A value naming no ancestor is ignored, so a leaked
variable never lets a stranger in. Wire the lock at the OUTERMOST entry points only (`q1.py compose`, a multi-worker
`compose.py` batch); wrap anything else heavy with `run`:

    .venv\Scripts\python.exe tools\machine_lock.py status
    .venv\Scripts\python.exe tools\machine_lock.py run --label "plan-mirror sweep" -- <command ...>
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from contextlib import AbstractContextManager, nullcontext
from datetime import datetime
from pathlib import Path
from types import TracebackType
from typing import Sequence

import psutil

from machine_lock_file import REPO, common_git_dir, holder, name_holder, open_lock, release, status, take

# The holder's pid, exported to every process it starts (module docstring, INHERITED).
HELD_ENV: str = "SERENDA_HEAVY_LOCK_PID"
# A waiter retries the lock every POLL_S and says whom it waits for every REPORT_S.
POLL_S: float = 1.0
REPORT_S: float = 60.0


def _inherited() -> bool:
    """True when this process or one of its ancestors holds the lock (`HELD_ENV` names it)."""
    held: str = os.environ.get(HELD_ENV, "")
    me: psutil.Process = psutil.Process()
    return held.isdigit() and int(held) in {me.pid, *(p.pid for p in me.parents())}


def _wait(lock_dir: Path, label: str) -> int:
    """A handle that holds the lock, waited for as long as it takes; whom it waits for is printed every REPORT_S."""
    fd: int = open_lock(lock_dir)
    start: float = time.monotonic()
    report_at: float = start
    while not take(fd):
        if time.monotonic() >= report_at:
            print(f"machine_lock: [{label}] waiting for {holder(lock_dir) or 'a holder'} -- "
                  f"{time.monotonic() - start:.0f} s so far", file=sys.stderr, flush=True)
            report_at = time.monotonic() + REPORT_S
        time.sleep(POLL_S)
    return fd


class HeavyJob:
    """`with HeavyJob(label):` holds the machine lock for the block, waiting for it first, and releases it however
    the block ends. Inside a holder's process tree it holds nothing and waits for nothing (module docstring)."""

    def __init__(self, label: str, *, lock_dir: Path | None = None, command: str | None = None) -> None:
        assert label.strip(), "a heavy job needs a non-empty label: it is what every waiting session prints"
        self._label, self._lock_dir = label.strip(), lock_dir
        self._command: str = command or subprocess.list2cmdline(sys.argv)
        self._fd: int | None = None
        self._before: str | None = None

    def __enter__(self) -> HeavyJob:
        if _inherited():
            return self
        lock_dir: Path = self._lock_dir or common_git_dir()
        self._fd, self._lock_dir = _wait(lock_dir, self._label), lock_dir
        name_holder(lock_dir, f"{self._label} (pid {os.getpid()}, {REPO}, since "
                              f"{datetime.now():%Y-%m-%d %H:%M:%S}): {self._command}")
        self._before = os.environ.get(HELD_ENV)
        os.environ[HELD_ENV] = str(os.getpid())
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        if self._fd is None:
            return
        assert self._lock_dir is not None
        name_holder(self._lock_dir, "")
        os.environ.pop(HELD_ENV)
        os.environ.update({} if self._before is None else {HELD_ENV: self._before})
        release(self._fd)
        self._fd = None


def heavy_job(label: str, *, lock_dir: Path | None = None, command: str | None = None) -> HeavyJob:
    """`with heavy_job(label):` -- the machine lock for the block (`HeavyJob`)."""
    return HeavyJob(label, lock_dir=lock_dir, command=command)


def heavy_job_if(heavy: bool, label: str) -> AbstractContextManager[object]:
    """The machine lock when *heavy*, else nothing: for an entry point heavy only at some sizes (a compose batch)."""
    return HeavyJob(label) if heavy else nullcontext()


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lock-dir", type=Path, default=None, help="where the lock lives (default: the common git dir)")
    sub = ap.add_subparsers(dest="action", required=True)
    sub.add_parser("status", help="who holds the machine lock, if anyone")
    r = sub.add_parser("run", help="run a command holding the machine lock: run --label X -- <command ...>")
    r.add_argument("--label", required=True, help="what this job is; every waiting session prints it")
    r.add_argument("command", nargs=argparse.REMAINDER)
    ns = ap.parse_args(argv)
    if ns.action == "status":
        print(status(ns.lock_dir or common_git_dir()), flush=True)
        return 0
    command: list[str] = ns.command[1:] if ns.command[:1] == ["--"] else ns.command
    assert command, "run needs the command to hold the lock for: machine_lock.py run --label X -- <command ...>"
    with heavy_job(ns.label, lock_dir=ns.lock_dir, command=subprocess.list2cmdline(command)):
        return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
