---
id: 4
slug: harmonic-direction-bonus-unconsumed
severity: medium
disposition: open
scope: subject_generator
rules: []
blocked_by: []
assignee:
---

## Problem

`countersubject.py:85` passes
`harmonic_direction_bonus=HARMONIC_DIRECTION_BONUS` (25) into
`ObjectiveWeights`, but `solver.py` never builds an objective term
from the field (solver.py:82 is its only occurrence in the file). The
bonus silently does nothing.

Severity medium rather than low because this one *lies*: unlike #0003
(visibly zeroed at the call site), the call site here looks active —
a reader of countersubject.py reasonably believes the CS objective
includes harmonic direction.

## Repro

```
grep -n "harmonic_direction" src/subject_generator/solver.py
```
Two hits, both declarations (constants import absent; field at :82).
No `model.Add`/objective construction references it.

## Impact

CS solutions are not steered toward deliberate harmonic direction
despite the code appearing to request it; any past tuning of
HARMONIC_DIRECTION_BONUS was tuning a dead knob.

## Fix sketch

Per v1_plan.md ruling 3: wire-but-zeroed. Implement the term, move the
weight to YAML, set default 0 (note: this *changes* the apparent
intent of the current call site, which passes 25 — the YAML default
should be ratified by the operator when wired). Alternatively, if the
term is unwanted, delete the constant and the call-site argument so
the code stops claiming it.
