---
id: 31
slug: lab-generate-serial-one-seed-per-request
severity: medium
scope: tools/lab
rules: []
disposition: implemented
blocked_by: []
---

# Lab "generate" sends one seed per request, defeating subject_runner's ProcessPoolExecutor — N-subject generation runs sequentially on one core

## Repro

In the lab UI, set candidate count to 10 and press **generate**. The run
is slow and CPU sits at a few percent (one core busy on a 48-core box);
the strip fills one card at a time.

## Diagnosis

The parallel path exists but is never reached.

`tools/lab/subject_runner.py:216` only spreads the seeds across processes
when the batch has more than one seed:

```python
if workers == 1 or len(tasks) == 1:
    results = [_one_seed_task(task) for task in tasks]   # sequential fallback
else:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(_one_seed_task, tasks))
```

But `generateCandidates()` in `tools/lab/static/index.html` looped over
the seeds and issued **one `/api/subjects/audition` request per seed**
(`seeds: [seed]`), awaiting each before the next. So every subprocess saw
`len(tasks) == 1` and took the sequential fallback — 10 CP-SAT solves on
one core, each preceded by a full `build_shadow` + subprocess spawn +
`drop_shadow` (`tools/lab/lab_core.py:583`), i.e. 10× the shadow setup.

The server's `_compose_lock` (`tools/lab/serve.py:88`) is a second wall:
even firing the 10 requests concurrently from the browser would serialize
them. Parallelism can only happen inside one multi-seed subprocess.

## Resolution

`generateCandidates()` now builds the full seed list and sends it in a
single `/api/subjects/audition` request. `subject_runner` then receives
`len(tasks) == count`, takes the `ProcessPoolExecutor` branch, and builds
the shadow tree once.

Verified end-to-end via `lab_core.audition_batch` (8 seeds, genre
invention / affect Freude) on a 48-core box: one 8-seed batch took 109s
vs 260s for eight single-seed calls (**2.4×**), with candidates
bit-identical per seed (pair hashes equal) — determinism preserved. The
residual gap from a theoretical 8× is per-seed solve-time variance: a
parallel batch finishes with its slowest seed, not a serialization bug.

Tradeoff accepted (operator ruling, single-batch option): cards now
arrive together when the batch completes rather than incrementally, and
**stop** cancels the whole batch instead of stopping between seeds. The
batch-wide `AUDITION_TIMEOUT_S` (180s) now applies to the whole strip;
`audition_batch` already returns a per-seed timeout record for every seed
in that case.
