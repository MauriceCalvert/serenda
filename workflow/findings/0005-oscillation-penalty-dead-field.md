---
id: 5
slug: oscillation-penalty-dead-field
severity: low
disposition: implemented
scope: subject_generator
rules: [D010]
blocked_by: []
assignee:
---

## Problem

`ObjectiveWeights.oscillation_penalty` (solver.py:72, a required
field — every caller must supply it) is never evaluated: the hard
oscillation ban at solver.py:472-476 (`d[k] != d[k+2]`, commented
"D010: generators prevent") supersedes the soft penalty entirely. The
field is ceremony; the constraint does the work.

## Repro

```
grep -n "oscillation" src/subject_generator/solver.py
```
Two hits: the field declaration (:72) and the hard-ban comment (:472).
No objective term.

## Impact

Dead-but-required parameter: callers must compute and pass a value
that cannot affect output. Misleads tuning and bloats SolverContext
plumbing.

## Fix sketch

Per v1_plan.md ruling 3: delete the field and all call-site arguments.
The hard ban is the D010-correct resolution (generators prevent;
guards detect) — do NOT resurrect the soft penalty. If a future zone
legitimately needs oscillation tolerance, that is a new ruling, not a
revival of this field.

## Resolution

Deleted (2026-06-16), per v1_plan ruling 3 ("oscillation_penalty is the
exception: proposed deletion"). The hard k+2 ban (solver.py
`model.add(d[k] != d[k+2])`) is retained as the D010-correct mechanism;
the soft penalty was never built. Removed:

- `ObjectiveWeights.oscillation_penalty` field and all call-site
  arguments (generate.py, countersubject.py, four test helpers).
- `OSCILLATION_PENALTY` constant (sg_constants.py) and its imports;
  the `oscillation_penalty` tunable (data/rules/sg_tunables.yaml); the
  lab knob (tools/lab/manifest.yaml).
- Doc drift: the spec's ObjectiveWeights example, the "Oscillation
  penalty" objective paragraph, and the test-list entry, all in
  docs/Tier4_Specs/subject_generator.md.

**R014 guard (the subtle part).** `oscillation_penalty` was the SOLE
witness in `relaxation.SG_PENALTY_TIERS`, so a naive delete would have
left the R014 magnitude-ordering guard (#0001) with nothing to check —
a validator that cannot fail. Instead:

- `SG_PENALTY_TIERS` is now empty (the true state: no soft knob prices
  an R014 class today; the never-relax-class fragment guard stays live).
- `assert_r014_ordering` gained a `penalty_tiers` parameter (defaulting
  to the live map) so the reject paths stay falsifiable via injected
  synthetic maps.
- `tests/relaxation_test.py` rewrites the two witness-dependent tests
  and adds two new reject fixtures (cross-tier magnitude inversion;
  wrong-tier mapping), all using synthetic maps.

**Misleading test repurposed.** `check_solver_penalises_oscillation`
passed only because of the hard ban, not the (dead) penalty — it would
have passed at penalty 0. Renamed to `check_solver_bans_oscillation`,
now asserting the hard ban directly with no oscillation knob present.

Byte-identity verified (the field was never read): Freude C seeds
42/2026 `.note`/`.mid` SHA-256 identical pre/post change. Full suite
459 passed, 1 xfailed.
