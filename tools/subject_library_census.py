"""Census of the LIBRARY subject composer (subject_quality_first.md P6 verification item 2 and addendum A11).

Composes compose_batch's OWN units -- seeds 0..N-1 x major / minor (C / Am) x the sweep's opening degrees x the
12-slot library schedule, at each frame length -- exactly as the DCP sweep does (the sweep brief, its rhythm
source and head-rhythm policy; analysis.device.library_census), and prints what they did against the written
predictions, stop rules and Bach (analysis.device.library_census_report). A STOP is a surprise that returns the
change to design, never a knob.

    .venv\\Scripts\\python.exe tools\\subject_library_census.py [--bars 1 2] [--units 100] [--workers 32]

One task per sweep unit, in worker processes with BLAS threads capped (blas_caps.BLAS_THREAD_CAPS). The worker count is
the operator's hardwired 16 (q1_compose.DEFAULT_BUDGET) or --workers, capped by the cpu count and by the FREE
COMMIT: each worker takes about _WORKER_COMMIT (a census worker's measured peak, about 105 MB, with half again
to spare) and _COMMIT_RESERVE stays free (32 GB and no pagefile, with other sessions running heavy jobs). The
argv-and-pool shell (A010); the measures and the report are pure src.
"""
import argparse
import ctypes
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial

from analysis.device.library_census import unit_records
from analysis.device.library_census_report import report
from blas_caps import BLAS_THREAD_CAPS
from q1_compose import DEFAULT_BUDGET
from subject_generator.subject_dcp_brief import build_search_brief
from subject_generator.subject_dcp_run import OPENING_DEGREES, modes_for

_METRE: tuple[int, int] = (4, 4)           # the library's frames: 4-4_1bar / 4-4_2bar
_HARMONIC_RHYTHM: str = "bar"
_WORKER_COMMIT: int = 160 * 2 ** 20
_COMMIT_RESERVE: int = 8 * 2 ** 30


class _MemoryStatus(ctypes.Structure):
    """Win32 MEMORYSTATUSEX: the commit limit and what of it is free."""
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def _free_commit() -> int:
    """The machine's free commit in bytes (Windows: MEMORYSTATUSEX.ullAvailPageFile)."""
    assert sys.platform == "win32", f"the free-commit cap reads Win32 memory status; this is {sys.platform}"
    status = _MemoryStatus()
    status.dwLength = ctypes.sizeof(_MemoryStatus)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)), "GlobalMemoryStatusEx failed"
    return int(status.ullAvailPageFile)


def _workers(asked: int) -> int:
    """*asked* workers capped by the cpu count and by the free commit above the reserve."""
    free: int = _free_commit()
    fits: int = (free - _COMMIT_RESERVE) // _WORKER_COMMIT
    assert fits >= 1, (
        f"free commit {free / 2 ** 30:.1f} GB leaves no room for one census worker above the "
        f"{_COMMIT_RESERVE / 2 ** 30:.0f} GB reserve: wait for the heavy jobs to finish, then run again")
    return min(asked, os.cpu_count() or 1, fits)


def main() -> int:
    parser = argparse.ArgumentParser(description="Census of the library subject composer, against Bach.")
    parser.add_argument("--bars", type=int, nargs="+", default=[1, 2], help="frame lengths in bars")
    parser.add_argument("--units", type=int, default=100, help="sweep seeds per (mode, opening degree)")
    parser.add_argument("--workers", type=int, default=DEFAULT_BUDGET)
    args = parser.parse_args()
    assert args.units >= 1 and args.workers >= 1 and all(b >= 1 for b in args.bars), (
        f"--units {args.units}, --workers {args.workers}, --bars {args.bars}: each at least 1")
    os.environ.update(BLAS_THREAD_CAPS)           # inherited by every spawned worker before BLAS loads
    workers: int = _workers(args.workers)
    archetype: str = build_search_brief(mode=modes_for("both")[0], seed=0, length_bars=1, metre=_METRE,
                                        harmonic_rhythm=_HARMONIC_RHYTHM).archetype
    units = [(bars, mode, opening, seed) for bars in args.bars for mode in modes_for("both")
             for opening in OPENING_DEGREES for seed in range(args.units)]
    task = partial(_unit, metre=_METRE, harmonic_rhythm=_HARMONIC_RHYTHM)
    # L016 exemption: a CLI's deliberate stdout report.
    print(f"census: {len(units)} units on {workers} workers (free commit {_free_commit() / 2 ** 30:.1f} GB)",
          file=sys.stdout, flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        done = list(pool.map(task, units, chunksize=4))
    for bars in args.bars:
        records = [r for unit, rows in zip(units, done) if unit[0] == bars for r in rows]
        print("\n".join(report(records, bars=bars, archetype=archetype)), file=sys.stdout, flush=True)
    return 0


def _unit(unit: tuple[int, str, int, int], *, metre: tuple[int, int], harmonic_rhythm: str) -> list[dict]:
    """One sweep unit's records (a worker's task)."""
    bars, mode, opening, seed = unit
    return unit_records(bars=bars, mode=mode, opening_degree=opening, seed=seed, metre=metre,
                        harmonic_rhythm=harmonic_rhythm)


if __name__ == "__main__":
    raise SystemExit(main())
