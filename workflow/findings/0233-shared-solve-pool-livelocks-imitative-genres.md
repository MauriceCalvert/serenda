---
id: 0233
slug: shared-solve-pool-livelocks-imitative-genres
severity: medium
disposition: open
scope: src/subject_generator/solve_pool.py, src/subject_generator/generate.py, tools/compose_run.py
rules: [A006, A008]
blocked_by: []
---

# The process-wide solve pool livelocks imitative genres: 65-75 threads at near-zero CPU

## Repro (observed, NOT yet reduced)

Composing imitative-genre subject pairs during #0136's additive proof (2026-08-01):

> **65-75 threads alive at near-zero CPU, and the OS timeouts stop firing.** A pair that
> composed in **154 s** an hour earlier would not finish at all in three later processes.

It cost the last 8 pairs of that proof. The symptom is a HANG, not slowness: near-zero CPU
across all threads is blocking, not contention.

## The static hazard, which is provable without the repro

`solve_pool.solve_batch` fans out over a **module-global, never-shut-down** `ThreadPoolExecutor`
(`solve_pool.py:32-61`), and waits on it inline:

```python
_pool: ThreadPoolExecutor | None = None          # process-wide, never shut down
...
pool: ThreadPoolExecutor = _pool_get()
return list(pool.map(lambda c: solve_pitch_sequence(ctx=c), ctxs))   # blocks here
```

Its safety rests on an invariant that is **documented but nowhere enforced** — the module
docstring asserts:

> "the two searches never overlap: the continuation generator is paused at each yield while
> the per-candidate countersubject search runs"

Both `countersubject._solve_best_cs_safe` and `continuation.search_continuations` call
`solve_batch`. If any call path lets a task *running on* `_pool` reach `solve_batch` again, it
submits to the same bounded pool and blocks waiting for a worker that cannot be freed — the
textbook `ThreadPoolExecutor` re-entrancy deadlock. Every worker parked on a future that needs
a worker is precisely "N threads, near-zero CPU, no timeout".

Imitative genres are the ones that exercise both searches hardest, which is consistent with
them being the only genres seen to hang.

## Why no timeout rescues it

Each solve runs under a **deterministic-time** budget (#0020) — CP-SAT work units, not
wall-clock. A blocked solve accumulates no work units, so the budget never trips. There is no
wall-clock ceiling anywhere on this path, which is why "the OS timeouts stop firing" rather
than the run failing cleanly.

## A second, independent defect on the same path

`SOLVE_WORKERS` is read **at import time** (`solve_pool.py:28-30`), defaulting to
`os.cpu_count()` — **48 on this machine**:

```python
SOLVE_WORKERS: int = max(1, int(os.environ.get("SERENDA_CS_SOLVE_WORKERS", os.cpu_count() or 1)))
```

`compose_run.py:170` sets that env var, but only at line 170 — long after its own line-20
top-level `from driver import compose` has already imported the engine. The write therefore
cannot affect the **parent** process at all; it reaches children only because Windows `spawn`
snapshots `os.environ` at `ProcessPoolExecutor` construction. Any entry point that reaches
`solve_batch` **without** going through `compose_run`'s pool (a direct call, a test, a tool)
silently gets a 48-thread pool. `tools/allgenres_survey.py` and `tools/genresamples_pool.py`
set the same var and inherit the same ordering fragility.

The comment at `compose_run.py:163-169` states the intent ("the child reads this on import") —
so the parent-process case is an unremarked gap, not a considered decision.

## An inert third hazard, recorded so it is not re-found

`generate._collect_passers` (`generate.py:242-255`) `return`s from **inside**
`with ThreadPoolExecutor(...)`, so `__exit__` runs `shutdown(wait=True)` and drains every
already-submitted task in the batch before returning. It is currently harmless only because
`PAIR_ATTEMPT_WORKERS = 1` makes each batch a single attempt. Raising that constant for
throughput would silently activate it.

## Fix direction

The re-entrancy is the root cause and the shared mutable pool is the mechanism, so the fix is
at the pool, not at the call sites: either make `solve_batch` re-entrancy-safe (solve inline
when already on a pool thread), or give the two searches separate pools with an enforced
non-overlap assert instead of a docstring claim. The `SOLVE_WORKERS` import-time read should
become a call-time read so no entry point can get 48 threads by accident.

## Reject fixture (E007)

A test that calls `solve_batch` from a task already running on `_pool` must complete rather
than hang (bounded by a wall-clock ceiling in the test, so a regression fails instead of
hanging the suite). And an entry point that sets `SERENDA_CS_SOLVE_WORKERS` after import must
still observe the set value.

## Provenance

Observed 2026-08-01 during #0136's additive proof; recorded 2026-08-01 from a static read of
the call path. **The repro has not been reduced to a test** — the hang was seen in whole-genre
composes, and the re-entrant call path above is a hypothesis consistent with every observed
symptom, not a demonstrated one. First work on this finding should be to reproduce it.
