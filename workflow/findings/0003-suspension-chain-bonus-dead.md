---
id: 3
slug: suspension-chain-bonus-dead
severity: low
disposition: open
scope: subject_generator
rules: []
blocked_by: []
assignee:
---

## Problem

`SUSPENSION_CHAIN_BONUS = 40` is defined in
`src/subject_generator/constants.py:143` but the knob is doubly dead:
the only call site passes zero (`countersubject.py:83`:
`suspension_chain_bonus=0`), and no objective term in
`solver.py::solve_pitch_sequence` consumes the `ObjectiveWeights`
field (solver.py:80 is the only occurrence in the file).

## Repro

```
grep -rn "suspension_chain_bonus\|SUSPENSION_CHAIN_BONUS" src/
```
Three hits: the constant, the zeroed call-site argument, the unused
dataclass field. No objective construction references it.

## Impact

The CS solver cannot reward suspension chains, the primary beat-level
tension engine of the style (pair_design.md section 8). A reader of
constants.py believes the bonus is active.

## Fix sketch

Per v1_plan.md ruling 3: wire-but-zeroed. Implement the objective term
(suspension chain detection across consecutive strong beats), load the
weight from YAML with default 0 so v8 output is byte-identical, and
expose it for the post-v1 calibration experiment. Do not enable before
the v1 pipeline can render the effect audible.
