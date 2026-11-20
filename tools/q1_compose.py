"""Q1's COMPOSE half (`tools/q1.py compose`): every item of the named sets becomes a job, and the jobs run
CONCURRENTLY under a budget of compose workers (operator 2026-09-29: use all cores for every parallelisable job;
"hardwire 32 workers for future"; lowered to 16 on 2026-10-04, "change 32 workers rule to 16 for the future"). Each
job takes as many slots as it runs seeds at once, the largest first, and gives them back when its compose exits. 16,
not every core: this machine has 32 GB and no pagefile, shared by parallel sessions; 44 composes at once hit the commit
limit (MemoryError), and a 32-worker subject sweep lost 15 of 32 units to it (2026-10-04). Every check
that can refuse (the tree's python, a set name, a shared destination, a bundle's projection) runs in the main
thread while the jobs are built, so a worker thread only runs its compose subprocess and writes its logs. Every
item writes only its own destination and `q1_diff` sorts the logs, so the order jobs finish in reaches no
compared byte; the first parallel run was proved byte-identical to a serial one of the same tree.
`q1_guard` runs every item: a hung item is killed with every process it started, no item waits on a leaked slot,
and a run in which an item hung, crashed or ran out of memory is INVALID, its folder marked and never diffed.
"""
from __future__ import annotations

import json
import math
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import publish_folder
from blas_caps import BLAS_THREAD_CAPS
from publisher._paths import PUBLISH_DIR
from q1_diff import INVALID_MARKER, LOG_PREFIX
from q1_guard import ROUND_DEADLINE_S, Budget, Outcome, Slots, invalid_reasons, run_watched
from q1_sets import SETS_FILE

BRIEF_INPUT = "_input_brief.yaml"
# The operator's hardwired worker count (2026-09-29 "hardwire 32 workers for future"; LOWERED to 16 on 2026-10-04: "change
# 32 workers rule to 16 for the future", after a 32-worker sweep lost 15 of 32 units to MemoryError).
DEFAULT_BUDGET = 16


@dataclass(frozen=True)
class Job:
    """One compose item: where it writes, how many seeds it runs at once, in how many rounds (its watchdog
    deadline is `ROUND_DEADLINE_S` a round), and its command tail."""
    dest: Path
    workers: int
    rounds: int
    tail: tuple[str, ...]


def _run(python: Path, tree: Path, job: Job, budget: Budget, lock: threading.Lock) -> Outcome:
    with Slots(budget, job.workers):
        code, stdout, stderr, seconds = run_watched(
            [str(python), str(tree / "tools" / "compose.py"), *job.tail, "--out", str(job.dest), "--no-pdf"],
            cwd=tree, env={**os.environ, **BLAS_THREAD_CAPS}, deadline_s=ROUND_DEADLINE_S * job.rounds)
    (job.dest / f"{LOG_PREFIX}stdout.txt").write_text(stdout, encoding="utf-8")
    (job.dest / f"{LOG_PREFIX}stderr.txt").write_text(stderr, encoding="utf-8")
    status: str = "HUNG (killed)" if code is None else f"exit {code}"
    with lock:
        print(f"{job.dest.name}: {status}, files {len(list(job.dest.iterdir()))}, {seconds:.0f} s", flush=True)
    return Outcome(job.dest, code, stdout + stderr)


def _mode(performed: bool) -> list[str]:
    """The compose's mode flags: `--mechanical` unless this is the performed pass (the humanised `.human.mid`)."""
    return [] if performed else ["--mechanical"]


def _item_job(dest: Path, item: Mapping[str, object], performed: bool, budget: int) -> Job:
    seeds = [str(s) for s in item["seeds"]]
    workers = min(budget, len(seeds))
    rounds = math.ceil(len(seeds) / workers)
    tail = ["--genre", str(item["genre"]), "--workers", str(workers)]
    tail += ["--home-key", str(item["key"])] if "key" in item else []
    tail += ["--consort", str(item["consort"])] if "consort" in item else []
    tail += [x for flag in ("subject", "affect", "idiom", "variant") if flag in item for x in (f"--{flag}", str(item[flag]))]
    return Job(dest, workers, rounds, tuple(tail + [x for s in seeds for x in ("--seed", s)] + _mode(performed)))


def _bundle_job(dest: Path, bundle: Path, performed: bool) -> Job:
    """A published bundle's job; its brief is projected and written HERE, in the main thread (it can refuse)."""
    brief_path, _ = publish_folder._piece(bundle)
    brief, seed, bars = publish_folder._brief_dict(brief_path)
    (dest / BRIEF_INPUT).write_text(json.dumps(brief, sort_keys=True), encoding="utf-8")
    return Job(dest, 1, 1, tuple([str(dest / BRIEF_INPUT), "--seed", str(seed), "--workers", "1"]
                                 + (["--bars", str(bars)] if bars is not None else []) + _mode(performed)))


def jobs_of(out_dir: Path, set_names: str, sets: Mapping[str, dict], *, performed: bool, budget: int) -> list[Job]:
    """Every compose item of the named sets as a job, its destination made, the largest first."""
    jobs: list[Job] = []
    for name in set_names.split(","):
        assert name in sets, f"no Q1 set {name!r}; the sets are {sorted(sets)} ({SETS_FILE})"
        body = sets[name]
        for item in body.get("composes", []):
            consort = f"_{item['consort']}" if "consort" in item else ""
            suffix = "".join(f"_{item[key]}" for key in ("idiom", "variant") if key in item)
            dest = out_dir / f"{name}_{item['genre']}{consort}{suffix}_{item.get('key', 'drawn')}"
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
            budget: int = DEFAULT_BUDGET) -> int:
    """Compose every item of *set_names* into *out_dir*: 0, or 1 when the run is INVALID (`q1_guard.invalid_reasons`).
    `INVALID_MARKER` sits in *out_dir* from the start and is removed only by a valid finish, so a run that is
    interrupted, raises or starves leaves a folder `q1_diff` refuses."""
    python = tree / ".venv" / "Scripts" / "python.exe"
    assert python.is_file(), f"{tree} has no .venv python; a tree composes with its own interpreter"
    assert budget >= 1, f"--budget is a number of cores >= 1, got {budget}"
    print(f"q1: {budget} concurrent compose workers", flush=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    marker: Path = out_dir / INVALID_MARKER
    marker.write_text("INCOMPLETE: q1 compose started here and has not finished valid\n", encoding="utf-8")
    jobs = jobs_of(out_dir, set_names, sets, performed=performed, budget=budget)
    tokens, lock = Budget(budget), threading.Lock()
    with ThreadPoolExecutor(max_workers=len(jobs) or 1) as pool:
        outcomes: list[Outcome] = [f.result() for f in [pool.submit(_run, python, tree, job, tokens, lock)
                                                         for job in jobs]]
    reasons: list[str] = invalid_reasons(outcomes)
    if not reasons:
        marker.unlink()
        return 0
    marker.write_text("\n".join(reasons) + "\n", encoding="utf-8")
    print(f"q1: INVALID RUN -- {len(reasons)} item(s) hung, crashed or ran out of memory; nothing here may be "
          f"diffed. Free memory (or lower --budget) and recompose:\n  " + "\n  ".join(reasons), flush=True)
    return 1
