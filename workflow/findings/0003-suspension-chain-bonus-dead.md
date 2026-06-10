---
id: 3
slug: suspension-chain-bonus-dead
severity: low
disposition: implemented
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

## Resolution

Implemented 2026-06-10 (v1.1 tension pass, item 1), exactly per the
sketch: `solver.py::solve_pitch_sequence` now builds reified
suspension variables per interior strong beat (preparation
`pl[k] == pl[k-1]`, dissonant degree class against the fixed voice via
add_modulo_equality + table reification, downward-step resolution
`pl[k+1] == pl[k] - 1`) plus chain variables over consecutive strong
beats, weighted by `suspension_individual_bonus` /
`suspension_chain_bonus`. The model is only extended when a weight is
nonzero, so the default keeps v8 byte-identical (sg suite incl.
determinism tests green). Weights load from the new
`data/rules/cs_weights.yaml` (zeros) in `countersubject.py`. The
piece-level rendering of the effect exists independently: the episode
solver's suspension license (same commit) makes `suspension_reward`
in solver_config.yaml reachable, and the episode renderer ties the
licensed pairs. tests/sg_solver_susp_test.py's xfail flips when a CS
weight moves.
