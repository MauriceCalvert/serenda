---
id: 5
slug: oscillation-penalty-dead-field
severity: low
disposition: open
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
