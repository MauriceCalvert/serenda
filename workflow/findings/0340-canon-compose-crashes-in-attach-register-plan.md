---
id: 340
slug: canon-compose-crashes-in-attach-register-plan
severity: medium
disposition: open
scope: planner.register_driver_step
rules: [L021]
blocked_by: []
---

## Problem

`compose --genre canon` crashes at plan time in the register campaign's S13.7 walk-stamp step
(`src/planner/register_driver_step.py`, `attach_register_plan`):

```
AssertionError: a figuration spec reached attach_register_plan with no gait_variant; the figure
register trajectory (stamp_figure_register) must run in build_spans before the register plan.
```

Mechanism (confirmed at b04525ab):

1. `run_register_plan` returns a NON-None result for canon -- the degenerate exempt frame from
   `_canon_plan` (S4.7).
2. `attach_register_plan`'s guard is `if result is None or not plan.figurations: return plan`.
   The canon plan carries figuration specs (`plan.figurations` is non-empty), so canon does NOT
   short-circuit -- it falls through to `_walk_targets` / `_stamp_walk`.
3. `_stamp_walk` asserts `gv is not None`. Canon's figuration specs carry no `gait_variant`
   (`stamp_figure_register`, the spun-figure trajectory pass, does not run for the canon Form), so
   the assert fires and the compose FAILS.

The guard conflates "produced a register result" with "is a spun-figure/walk genre." The canon
degenerate path (a by-construction one-band frame, no walk) should not reach walk-stamping at all;
it should return `plan` unchanged the way the imitative dark path does. L021: the assert is doing
its job (surfacing an ordering violation at source), but the caller is routing a genre into a path
its plan was never built for.

## Repro

From an external worktree, with the §0 BLAS caps set:

```
.venv\Scripts\python.exe tools\compose.py --genre canon --home-key C --seed 1000 --out <dir>
```

-> `seed 1000: FAILED: a figuration spec reached attach_register_plan with no gait_variant`.
Reproduces identically on pristine `master` (b04525ab) -- pre-existing, NOT introduced by the
#0339 slice-membership refactor (`run_register_plan` takes the same `_canon_plan` path before and
after: `plan.genre == "canon"` and `brief.canon is not None` are both true for canon).

Introduced by the register campaign: `attach_register_plan` is new S13.7 code; before it, the
driver had no walk-stamp step to route canon into.

## Coverage

No test drives `attach_register_plan` (or `compose --genre canon`) end to end -- the walk-stamp
seam is untested on the canon path (adjacent to the #0338 carrier-thread coverage gap). Discovered
by an incidental confirming compose during the #0339 drain, not by any checker.

## Impact

`compose --genre canon` is dead -- a first-class roster genre with a spec-defined register
degenerate path (S4.7) cannot be composed. Whether canon compose is a currently-supported target
(vs. only its invariant test) is worth confirming in the fixing session; either way the campaign
introduced a hard crash on it.

## Fix sketch

Root-cause candidates for the fixing session to adjudicate (do not quick-fix):
- `attach_register_plan` should treat the canon degenerate result like the imitative dark path --
  gate walk-stamping on the SCRIPT regime / spun-figure genre, not merely on `result is not None`
  and `plan.figurations`. The canon frame feeds ledger/trace only; it has no walk to stamp.
- Confirm WHY the canon plan carries figuration specs with no `gait_variant` and whether that is
  itself correct (the canon Form's cells are the subject re-barred, not spun figures).

Ship a red fixture: `compose --genre canon` (or a direct `attach_register_plan` unit) that MUST
NOT throw, plus the never-reached branch a passing canon exercises (E007).
