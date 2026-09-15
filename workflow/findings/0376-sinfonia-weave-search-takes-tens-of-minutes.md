---
id: 376
slug: sinfonia-weave-search-takes-tens-of-minutes
severity: high
disposition: open
scope: weave
rules: []
blocked_by: []
---

## Problem

Operator ruling 2026-09-15: several minutes for a compose is unacceptable.
`tools/compose.py --genre sinfonia --seed 7` (BLAS caps set, worktree `s/pitch-tables-guide`) ran
19 minutes on one core without finishing and was killed.

Sampled live, the Python 3.14 `sys.remote_exec` stack and locals dumps show:

- **Where.** The worker was in `weaver._assemble` / `_try`, the Step-3 backtracking gate-repair.
  It was still on the FIRST subject (`_weave_body_substituting` `attempt=0`), with 15,250 of the
  20,000-node `_NODE_CAP` spent.
- **Node rate: about 13 nodes/s** (395 nodes in 30 s), so about 75 ms per node. Every node runs
  `_clean_with` → `gate_faults` → a full `check_piece` over a 6-bar window. The sampled frame was
  inside `piece_checker_timeline._sounding_walk` Fraction comparisons, under
  `exposed_second_over_sustain`.
- **Refusal is found only by exhausting the budget.** One refused subject therefore costs about
  25 minutes. `_weave_body_substituting` then draws the next pool subject and starts a fresh
  20,000-node search. That repeats up to `_WEAVE_SUBSTITUTION_CAP` = 256 times; the
  `4-4_1bar_bar_3v` pool holds about 180 subjects, and the 2026-08-31 ruling puts refusals at about
  40% of triples. The worst case is hours.

Not caused by the L002 pitch-table merge on that branch. It touches no checker or search code; the
weave tables it merged are value-identical, and `weave_realizer_test` is green.

## Repro

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/Scripts/python.exe tools/compose.py --genre sinfonia --seed 7 --out <dir>
```

It does not finish within minutes. While it runs, `sys.remote_exec(<worker pid>, <script>)`, with a
script that dumps `sys._current_frames()`, shows `weaver._try` and the draining `budget` list.

## Why its own session

The root is two design questions, not a constant; turning `_NODE_CAP` is a knob, which
way_of_working forbids.

1. **The per-node gate is a full checker run.** Profile `check_piece` on a window, and ask whether
   the gate can be incremental: only the pairs and bars the new block touches.
2. **Inadmissibility is discovered by exhausting a 20,000-node search**, not by upstream admission.
   `weaver_tables.py` says an inadmissible complex is refused there, upstream; this subject/itinerary
   pair was not. What cheap test predicts a refusal?

Acceptance is fresh (E008): the fix is judged on runtime and on the ear, never by diffing against
old woven output. The E008 carve-out `weave_realizer_test` must stay green.
