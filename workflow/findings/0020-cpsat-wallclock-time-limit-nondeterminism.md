---
id: 0020
slug: cpsat-wallclock-time-limit-nondeterminism
severity: high
disposition: implemented
scope: subject_generator/solver.py
rules: [A005]
blocked_by: []
---

# CP-SAT wall-clock time limit makes compose output load-dependent

## Repro

Statistical, observed 2026-06-11 during the v1_4 M2 byte-identity
check, all on the SAME code (commit 7c958c9):

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 13 --out X
```

- first run (output/m1_check):  invention_C_13.note MD5
  F9CF75193B945B759A8580CBEC951444, 3 errors
- every later run (output/m2_check, _b, _c, _stash): MD5
  884B097F027DC2D11064D3B1531F3DC6, 4 errors

Seeds 42/7/99/2026 hashed identically across all runs.

## Cause

src/subject_generator/solver.py:656-657 sets

```
solver.parameters.max_time_in_seconds = ctx.time_limit_ms / 1000
solver.parameters.num_workers = 1  # single thread for determinism
```

Single-threaded search is deterministic per explored node, but the
cutoff is WALL-CLOCK: under different machine load the solver
explores a different number of branches before 800 ms expires and
returns a different incumbent for borderline solves. Seed 13's
continuation solve sits at such a boundary. Acceptance criterion 1
(same brief + seed -> byte-identical output) holds only per
machine-state, which is not what it promises. The v1_3 determinism
verification (hash-equal re-run) passed because consecutive runs
share machine state.

## Proposed resolution (needs a freeze ruling)

Replace the wall-clock limit with CP-SAT's deterministic budget
(`solver.parameters.max_deterministic_time`), calibrated so current
seeds keep their outputs where possible. This is a ruling-3-relevant
change: borderline seeds (at least seed 13) WILL flip to whichever
incumbent the deterministic budget reaches, so the operator must
ratify it like a weight move (the v1_4 OD-2 audition batch is the
natural vehicle). Until then, treat cross-run hash comparisons on
this machine as valid only between consecutive runs.

## Resolution

Implemented 2026-06-12 (v1_5_plan N1; OD-D operator-ruled).
solver.parameters.max_deterministic_time replaces
max_time_in_seconds in subject_generator/solver.py, units mapped
1:1 from the historical budget (0.8 dsec subject / 0.2 dsec CS); no
wall-clock backstop, since that would reintroduce the
nondeterminism in exactly the heavy cases. ctx.time_limit_ms now
denotes deterministic milliseconds (documented at the assignment).

Calibration outcome: ZERO flips — all five batch seeds compose
byte-identical to the operator-approved output/v1_4. Under-load
verification: two CONCURRENT seed-13 composes run while the full
pytest suite saturated the CPU both hashed equal to v1_4 (the
wall-clock version demonstrably flipped seed 13 under comparable
conditions). Suite 411 green.
