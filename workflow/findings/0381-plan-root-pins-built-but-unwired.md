---
id: 381
slug: plan-root-pins-built-but-unwired
severity: low
disposition: open
scope: planner.root_pin, realizer.spun_support, realizer.spun_suspension
rules: [L017]
blocked_by: []
---

## Problem

`planner.root_pin.plan_root_pins` (`src/planner/root_pin.py:27`) builds one `RootPin` per harmonic
slot, and its only caller is `tests/root_pin_test.py`. The realizer re-derives the same decision
inline as a positional `state_root` flag (`src/realizer/spun_support.py:186-190`,
`src/realizer/spun_suspension.py:165-168`), citing `root_pin.md` but reading no `RootPin`, and
`HarmonicSlot` carries no pin. One decision has two homes (L017), and the planner's is dead.

## Repro

```
git grep -n "plan_root_pins" -- src tests
git grep -n "state_root=" -- src/realizer
```

## Ruling (operator, 2026-09-15)

Wire it rather than retire it (survey tranche B, question 3).

## Why its own session

Wiring is not a call-site edit. `register_authority_specs.md` §13.14 (S6, obligations) names the
arrival pins (`plan_root_pins`) as core §13.7 work of the register campaign, beside the bass-function
line and the solver's obligation term, and S3-S8 have no build outcome yet. Replacing the realizer's
inline flag with the planner's pin moves which voice states each root and on which onset: a surface
change that needs the operator's ear, not a byte-neutral wire. `root_pin.md`'s Stage 5 (the checker
throw) stays abandoned; `chord_not_stated` remains a warning.
