"""Q1's GUARD (`tools/q1_compose.py` runs every item through it): the budget's slots, the watchdog, the verdict.

On 2026-09-30 a Q1 at the hardwired 32 workers, while other sessions held most of this machine's commit (32 GB and
no pagefile, so the commit limit is its RAM), lost 23 composes to MemoryError; one compose's seed pool, a worker's
result lost, sat idle, and Q1 waited on it -- and a second item waited on the budget behind it -- for 70 minutes.
The count stays the operator's hardwired 32 (2026-09-29; a memory-derived cap was built then and removed by his
ruling, `--budget` lowers it by hand). What the guard makes impossible is the WAIT and the MISREADING:
- `run_watched`: an item still running after its deadline (`ROUND_DEADLINE_S` per round of seeds) is HUNG, and it
  and every process it started -- tracked while it runs, so a seed worker orphaned by its compose's sudden death is
  killed too -- are killed. Its output goes to files, never pipes, so no surviving process can hold the reader.
- `Slots`: a job's budget slots are given back however its run ends, so no item waits on a leaked slot.
- `starved`: an item that hung, crashed (an exit code compose never returns) or ran out of memory (every signature
  the commit limit leaves: `MemoryError`, WinError 1455, a broken process pool, a thread that cannot start) makes
  the run INVALID. `q1_compose.compose` keeps `q1_diff.INVALID_MARKER` in the output folder from its start until a
  valid finish, and both of `q1_diff`'s readers refuse a marked folder: a starved run never reads as a moved note.
"""
from __future__ import annotations

import io
import shutil
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Mapping

import psutil

from compose_run import EXIT_INCOMPLETE, EXIT_OK

# The watchdog, per ROUND of an item's seeds (an item of s seeds on w workers runs ceil(s / w) rounds). A whole Q1
# at 32 workers takes about 90 s, so no seed compose takes longer; a round still running after 5 minutes is hung.
ROUND_DEADLINE_S: float = 300.0
# How often a running item's process tree is read (its descendants recorded for the kill) and its exit polled.
POLL_S: float = 1.0
# What the commit limit leaves in a compose's logs (module docstring). An assertion's refusal is none of these.
STARVED_SIGNATURES: tuple[str, ...] = (
    "MemoryError", "WinError 1455", "paging file is too small", "BrokenProcessPool", "terminated abruptly",
    "can't start new thread")


@dataclass(frozen=True)
class Outcome:
    """How one item's compose ended: its exit code (None: HUNG, killed by the watchdog) and its logs' text."""
    dest: Path
    returncode: int | None
    log: str


class Budget:
    """Worker slots: a job holds its worker count while its compose runs (`Slots`)."""

    def __init__(self, total: int) -> None:
        self._total = total
        self._free = total
        self._cv = threading.Condition()

    def take(self, n: int) -> None:
        assert 1 <= n <= self._total, f"a job of {n} workers can never run under a budget of {self._total}"
        with self._cv:
            self._cv.wait_for(lambda: self._free >= n)
            self._free -= n

    def give(self, n: int) -> None:
        with self._cv:
            self._free += n
            self._cv.notify_all()


class Slots:
    """`with Slots(budget, n):` holds n slots for the block and gives them back however it ends (an exception
    included), so no other job waits on a slot a failed run leaked."""

    def __init__(self, budget: Budget, n: int) -> None:
        self._budget, self._n = budget, n

    def __enter__(self) -> Slots:
        self._budget.take(self._n)
        return self

    def __exit__(self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        self._budget.give(self._n)


def _descendants(pid: int) -> list[psutil.Process]:
    """Every live process under *pid* (the command `run_watched` started: its `Popen` holds the process's handle,
    so Windows never reuses the pid meanwhile); empty once it has exited. Each carries its create time, so a pid
    reused later is never taken for it."""
    try:  # lawcheck: L001 the process can exit between the poll that saw it running and this read -- an OS race no prior check closes; nothing is then under it to record
        return psutil.Process(pid).children(recursive=True)
    except psutil.NoSuchProcess:
        return []


def _kill_recorded(root: int, recorded: dict[int, psutil.Process]) -> None:
    """Kill *root*'s tree (`taskkill /T`) and every recorded descendant still running -- one orphaned by its
    parent's death is out of the tree's reach -- then wait for them to go."""
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(root)], capture_output=True, check=False)
    alive: list[psutil.Process] = [p for p in recorded.values() if p.is_running()]
    for p in alive:
        subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], capture_output=True, check=False)
    psutil.wait_procs(alive, timeout=30)


def run_watched(cmd: list[str], *, cwd: Path, env: Mapping[str, str],
                deadline_s: float) -> tuple[int | None, str, str, float]:
    """Run one command to completion or to *deadline_s*: `(returncode, stdout, stderr, seconds)`, the returncode None
    when it outlived the deadline. Its output goes to files (read back exactly as `communicate(text=True)` decodes
    a pipe: the locale encoding, universal newlines), so nothing it leaves running can block the read; every
    descendant it started is recorded while it runs and killed when it ends, hung or not (module docstring)."""
    start: float = time.monotonic()
    scratch: Path = Path(tempfile.mkdtemp(prefix="q1_item_"))
    out_path, err_path = scratch / "stdout", scratch / "stderr"
    with out_path.open("wb") as out, err_path.open("wb") as err:
        proc = subprocess.Popen(cmd, cwd=cwd, env=dict(env), stdout=out, stderr=err)
        recorded: dict[int, psutil.Process] = {}
        while proc.poll() is None and time.monotonic() - start < deadline_s:
            recorded.update((p.pid, p) for p in _descendants(proc.pid))
            time.sleep(POLL_S)
        hung: bool = proc.poll() is None
        _kill_recorded(proc.pid, recorded)
        proc.wait()
    encoding: str = io.text_encoding(None)   # what a text-mode pipe decodes with ("locale", or UTF-8 mode's "utf-8")
    stdout: str = out_path.read_text(encoding=encoding)
    stderr: str = err_path.read_text(encoding=encoding)
    shutil.rmtree(scratch, ignore_errors=True)
    return (None if hung else proc.returncode), stdout, stderr, time.monotonic() - start


def starved(outcome: Outcome) -> str | None:
    """Why *outcome* makes its run INVALID, or None: HUNG; a crash (an exit code compose never returns: it exits
    `EXIT_OK` or `EXIT_INCOMPLETE`, a refusal included); or a `STARVED_SIGNATURES` line in its logs."""
    if outcome.returncode is None:
        return "HUNG, killed after the watchdog deadline"
    if outcome.returncode not in (EXIT_OK, EXIT_INCOMPLETE):
        return f"crashed with exit code {outcome.returncode:#x}"
    hits: list[str] = [s for s in STARVED_SIGNATURES if s in outcome.log]
    return f"out of memory ({', '.join(hits)})" if hits else None


def invalid_reasons(outcomes: list[Outcome]) -> list[str]:
    """Why a run cannot be compared: one line per item `starved` names (empty: the run is valid)."""
    return [f"{o.dest.name}: {why}" for o in outcomes if (why := starved(o)) is not None]
