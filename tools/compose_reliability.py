"""Exercise Composer briefs overnight and keep reproducible, classified results."""
import argparse
import json
import os
import re
import sys
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from itertools import islice
from pathlib import Path
from time import monotonic

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent / 'composer'))

from compose_reliability_cases import cases, sample
from composer_inputs import compose_brief
from machine_lock import heavy_job
from q1_guard import Outcome, run_watched, starved

ROOT = Path(__file__).resolve().parents[1]
BLAS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")


def _verdict(folder, code, log):
    if why := starved(Outcome(folder, code, log)):
        return "infrastructure", why
    if code:
        errors = re.findall(r"^(?:AssertionError|ValueError|RuntimeError|ERROR [^:]*):.*", log, re.M)
        return "compose_failure", errors[-1] if errors else log[-600:].strip()
    summary = folder / "batch_summary.txt"
    if summary.is_file():
        parts = summary.read_text(encoding="ascii").splitlines()[1].split()
        if parts[3] != "0":
            faults = [line for line in log.splitlines() if "ERROR checker." in line]
            return "checker_error", faults[0] if faults else f"{parts[3]} checker errors"
    return "pass", ""


def check(case, root, timeout):
    index, (genre, round_index, seed, sample_seed) = case
    folder = root / f"{index:06d}_{genre}_{seed}"
    record = {"case": index, "genre": genre, "seed": seed, "round": round_index, "sample_seed": sample_seed}
    try:  # lawcheck: L001 keep resolver refusals separate from accepted composition failures
        sampled = sample(genre, round_index, seed, sample_seed)
        record["request"] = sampled
        brief, _ = compose_brief(sampled, root / "uploads")
    except (AssertionError, ValueError) as error:
        return {**record, "status": "preflight_refusal", "reason": str(error)}
    folder.mkdir(exist_ok=True)
    path = folder / "input.yaml"
    path.write_text(yaml.safe_dump(brief), encoding="utf-8")
    flags = (["--pdf", "--annotate"] if index % 5 == 0 else ["--no-pdf"]) + (  # lawcheck: L028 sample PDF by case index
        ["--mechanical"] if index % 2 else [])  # lawcheck: L028 alternate mechanical and humanised MIDI cases
    command = [sys.executable, str(ROOT / "tools" / "compose.py"), str(path), "--out", str(folder), *flags]
    env = {**os.environ, **dict.fromkeys(BLAS, "1"), "PYTHONUTF8": "1"}
    code, stdout, stderr, seconds = run_watched(command, cwd=ROOT, env=env, deadline_s=timeout)
    log = stdout + "\n" + stderr
    (folder / "compose.log").write_text(log, encoding="utf-8")
    status, reason = _verdict(folder, code, log)
    return {**record, "brief": str(path), "flags": flags, "seconds": seconds, "status": status, "reason": reason}


def _submit(pool, stream, root, timeout):
    case = next(stream, None)
    return None if case is None else pool.submit(check, case, root, timeout)


def _record(root, record, counts, recent):
    counts[record["status"]] += 1
    attempted = sum(counts[k] for k in ("pass", "compose_failure", "checker_error", "infrastructure"))
    failures = attempted - counts["pass"]
    if record["status"] != "preflight_refusal":
        recent.append(record["status"] != "pass")
    with (root / "results.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(record, ensure_ascii=False) + "\n")
    report = {"counts": dict(counts), "attempted": attempted, "failure_rate": failures / attempted if attempted else None,
              "recent_attempts": len(recent), "recent_failures": sum(recent)}
    temporary = root / "summary.tmp"
    temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temporary.replace(root / "summary.json")


def run(root, hours, workers, limit, timeout):
    root.mkdir(parents=True, exist_ok=True)
    assert not (root / "results.jsonl").exists(), "Use a new directory so results from different revisions do not mix."
    deadline = monotonic() + hours * 3600
    stream = enumerate(islice(cases(), limit), start=1)
    counts, recent = Counter(), deque(maxlen=600)
    with heavy_job(f"Composer reliability sweep -> {root}"), ThreadPoolExecutor(workers) as pool:
        jobs = {job for _ in range(workers) if (job := _submit(pool, stream, root, timeout)) is not None}
        while jobs:
            done, jobs = wait(jobs, return_when=FIRST_COMPLETED)
            for job in done:
                _record(root, job.result(), counts, recent)
                if monotonic() < deadline and (len(recent) < recent.maxlen or any(recent)):
                    if (next_job := _submit(pool, stream, root, timeout)) is not None:
                        jobs.add(next_job)
    print(dict(counts), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hours", type=float, default=8)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--case-timeout", type=float, default=180)
    args = parser.parse_args()
    run(args.out.resolve(), args.hours, args.workers, args.limit, args.case_timeout)


if __name__ == "__main__":
    main()
