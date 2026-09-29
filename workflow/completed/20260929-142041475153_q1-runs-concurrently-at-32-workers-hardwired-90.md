## 2026-09-29 (14:20) — Q1 runs concurrently at 32 workers (hardwired; ~90 s instead of ~40 min)

Q1 runs its compose items concurrently: 32 workers, the operator's hardwired count (2026-09-29, "use all cores efficiently for all future parallelisable work", then "hardwire 32 workers for future").

- `tools/q1_compose.py` (new) holds the compose half of `tools/q1.py`, which keeps the CLI.
  - Every item becomes a job; the jobs run on a thread pool, each taking as many worker slots as it runs seeds at once, the largest first.
  - Every check that can refuse runs in the main thread before any job starts: the tree's python, a set name, a destination two items would share, a bundle's projection.
  - `--budget` overrides the 32.
- `tools/q1_test.py`:
  - the job list is tested pure (`jobs_of`);
  - a budget test proves no more slots run at once than the budget holds;
  - a shared destination and a tree without its python are refused.
- The first attempt ran 44 at once and failed: the machine has 32 GB and no pagefile, so the commit limit is its RAM, and most composes died of MemoryError / STATUS_COMMITMENT_LIMIT.
  - A memory-derived cap was built and measured: a sinfonia's compose tree peaks at 0.94 GB, a prelude's at 0.09 GB.
  - At 16 workers the run took 97 s and used at most 2.4 GB of commit; at 33 it took 86 s, used about 4 GB, and ran at ~70% CPU.
  - He then ruled a fixed 32, and the dynamic cap was removed.
- Proof: both parallel runs of master 9f1936cd6's tree (K9d) were byte-identical to the serial Q1 of the same tree: 1622 of 1622 files, with identical exit codes and file counts.
- Docs: design S10.0 (the Q1 bullet) and `workflow/way_of_working.md` (a standing constraint: parallelise at 32, why memory binds, prove a newly parallel gate once against a serial run).
- Gate: 32 q1 tests pass, lawcheck is clean, M008 is within the caps (q1_compose 70 statements, q1 23).
