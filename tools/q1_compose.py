"""Q1's COMPOSE half (`tools/q1.py compose`): every item of the named sets becomes a job, and the jobs run
CONCURRENTLY under a budget of compose workers (operator 2026-09-29: use all cores for every parallelisable job;
"hardwire 32 workers for future"). Each job takes as many slots as it runs seeds at once, the largest first, and
gives them back when its compose exits. 32, not every core: this machine has 32 GB and no pagefile, and 44 composes
at once hit the commit limit (MemoryError); at 32-33 a Q1 takes about 90 s at 70% CPU with commit to spare. Every check
that can refuse (the tree's python, a set name, a shared destination, a bundle's projection) runs in the main
thread while the jobs are built, so a worker thread only runs its compose subprocess and writes its logs. Every
item writes only its own destination and `q1_diff` sorts the logs, so the order jobs finish in reaches no
compared byte; the first parallel run was proved byte-identical to a serial one of the same tree.
"""
from __future__ import annotations

import json
import os
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import publish_folder
from publisher._paths import PUBLISH_DIR
from q1_diff import LOG_PREFIX
from q1_sets import SETS_FILE

BRIEF_INPUT = "_input_brief.yaml"
# The operator's hardwired worker count (2026-09-29, "hardwire 32 workers for future"; module docstring).
DEFAULT_BUDGET = 32
ENV_CAPS = {k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}


@dataclass(frozen=True)
class Job:
    """One compose item: where it writes, how many seeds it runs at once, and its command tail."""
    dest: Path
    workers: int
    tail: tuple[str, ...]


class _Budget:
    """Core tokens: a job takes its worker count before its compose starts and gives it back when it exits."""

    def __init__(self, total: int) -> None:
        self._free = total
        self._cv = threading.Condition()

    def take(self, n: int) -> None:
        with self._cv:
            self._cv.wait_for(lambda: self._free >= n)
            self._free -= n

    def give(self, n: int) -> None:
        with self._cv:
            self._free += n
            self._cv.notify_all()


def _run(python: Path, tree: Path, job: Job, budget: _Budget, lock: threading.Lock) -> None:
    budget.take(job.workers)
    res = subprocess.run([str(python), str(tree / "tools" / "compose.py"), *job.tail, "--out", str(job.dest),
                          "--no-pdf"], cwd=tree, env={**os.environ, **ENV_CAPS}, capture_output=True, text=True)
    budget.give(job.workers)
    (job.dest / f"{LOG_PREFIX}stdout.txt").write_text(res.stdout, encoding="utf-8")
    (job.dest / f"{LOG_PREFIX}stderr.txt").write_text(res.stderr, encoding="utf-8")
    with lock:
        print(f"{job.dest.name}: exit {res.returncode}, files {len(list(job.dest.iterdir()))}", flush=True)


def _mode(performed: bool) -> list[str]:
    """The compose's mode flags: `--mechanical` unless this is the performed pass (the humanised `.human.mid`)."""
    return [] if performed else ["--mechanical"]


def _item_job(dest: Path, item: Mapping[str, object], performed: bool, budget: int) -> Job:
    seeds = [str(s) for s in item["seeds"]]
    workers = min(budget, len(seeds))
    tail = ["--genre", str(item["genre"]), "--workers", str(workers)]
    tail += ["--home-key", str(item["key"])] if "key" in item else []
    tail += ["--consort", str(item["consort"])] if "consort" in item else []
    return Job(dest, workers, tuple(tail + [x for s in seeds for x in ("--seed", s)] + _mode(performed)))


def _bundle_job(dest: Path, bundle: Path, performed: bool) -> Job:
    """A published bundle's job; its brief is projected and written HERE, in the main thread (it can refuse)."""
    brief_path, _ = publish_folder._piece(bundle)
    brief, seed, bars = publish_folder._brief_dict(brief_path)
    (dest / BRIEF_INPUT).write_text(json.dumps(brief, sort_keys=True), encoding="utf-8")
    return Job(dest, 1, tuple([str(dest / BRIEF_INPUT), "--seed", str(seed), "--workers", "1"]
                              + (["--bars", str(bars)] if bars is not None else []) + _mode(performed)))


def jobs_of(out_dir: Path, set_names: str, sets: Mapping[str, dict], *, performed: bool, budget: int) -> list[Job]:
    """Every compose item of the named sets as a job, its destination made, the largest first."""
    jobs: list[Job] = []
    for name in set_names.split(","):
        assert name in sets, f"no Q1 set {name!r}; the sets are {sorted(sets)} ({SETS_FILE})"
        body = sets[name]
        for item in body.get("composes", []):
            consort = f"_{item['consort']}" if "consort" in item else ""
            dest = out_dir / f"{name}_{item['genre']}{consort}_{item.get('key', 'drawn')}"
            dest.mkdir(parents=True, exist_ok=True)
            jobs.append(_item_job(dest, item, performed, budget))
        for bundle in sorted(p for p in PUBLISH_DIR.iterdir() if p.is_dir()) if "briefs" in body else []:
            dest = out_dir / f"{name}_{bundle.name}"
            dest.mkdir(parents=True, exist_ok=True)
            jobs.append(_bundle_job(dest, bundle, performed))
    dests = [j.dest for j in jobs]
    assert len(set(dests)) == len(dests), f"two items share a destination: {sorted(d.name for d in dests)}"
    return sorted(jobs, key=lambda j: -j.workers)


def compose(out_dir: Path, set_names: str, tree: Path, sets: Mapping[str, dict], *, performed: bool = False,
            budget: int = DEFAULT_BUDGET) -> None:
    python = tree / ".venv" / "Scripts" / "python.exe"
    assert python.is_file(), f"{tree} has no .venv python; a tree composes with its own interpreter"
    assert budget >= 1, f"--budget is a number of cores >= 1, got {budget}"
    print(f"q1: {budget} concurrent compose workers", flush=True)
    jobs = jobs_of(out_dir, set_names, sets, performed=performed, budget=budget)
    tokens, lock = _Budget(budget), threading.Lock()
    with ThreadPoolExecutor(max_workers=len(jobs) or 1) as pool:
        for future in [pool.submit(_run, python, tree, job, tokens, lock) for job in jobs]:
            future.result()
