---
id: 340
slug: canon-compose-crashes-in-attach-register-plan
severity: medium
disposition: implemented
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

## Resolution

Adjudicated candidate 1. `attach_register_plan` now gates the S13.7 walk-stamp on the canon
degenerate path: the guard is `if result is None or brief.canon is not None or not
plan.figurations: return plan`. `brief.canon is not None` is the same degenerate-path signal
`run_register_plan` itself branches on (`_canon_plan`, S4.7) -- a structural data lock, not a genre
name (M010-clean); the canon frame is drawn + traced inside `run_register_plan` and feeds only
ledger/trace, so it now returns `plan` unchanged exactly as the imitative dark path (`result is
None`) does.

Candidate 2 confirmed: canon's figuration specs are `canon_spans.canon_cycles`' ground re-barring
(`spun_cell` and `gait_variant` both None by construction) -- correct, because `stamp_figure_register`
(the spun-figure trajectory pass) does not run for the canon Form. So `spun_cell is None` was
REJECTED as the skip predicate: `stamp_figure_register` stamps its carrier `gait_variant` onto EVERY
fig (including non-spun ones) in the spun genres, so a `spun_cell is None` / `gait_variant`-present
fig is legitimate on the invention/prelude paths -- skipping on `spun_cell` would have regressed
them. The canon-path gate is byte-identical for every non-canon genre (only canon sets
`brief.canon`); invention/prelude compose unchanged. L021's `_stamp_walk` assert is preserved intact
for the spun paths.

Red fixture: `tests/register_canon_path_test.py` --
`check_attach_register_plan_does_not_crash_on_the_canon_degenerate_path` builds a real C-major canon
(lock 4/-12, one ground cycle + coda) and asserts attach returns the plan with every fig
byte-untouched. Verified RED on the pre-fix guard (the `_stamp_walk` gait_variant AssertionError)
and GREEN after. Confirmed end to end: `compose --genre canon --home-key C --seed 1000` no longer
crashes (composes 26 bars / 466 notes); invention compose unaffected.

Impact question resolved by operator ruling (2026-08-28): `compose --genre canon` is **NOT a
full-piece publish target** -- only its dux/comes invariant matters, not whole-piece counterpoint
cleanliness. With the crash gone, canon composes but carries hard realization faults (voice_unison,
parallel_perfect -- a #0325-class unison collapse in `canon_line`, independent of the register plan,
which is byte-inert for canon). Per that ruling these are ACCEPTED, not filed, and
`tests/canon_invariant_test.py::check_composed_canon_is_strict_and_clean` is knowingly left RED (it
was already red on master via this crash; operator directed no test change).

Operator note (2026-08-28) on the root of those faults: a strict canon needs a SUBJECT stricter
than a stretto subject -- the dux/comes lock (`comes(t) == dux(t - distance) + interval`) makes the
line answer itself at the whole-ground offset, a harder self-consonance constraint than stretto's --
so whole-piece canon cleanliness awaits **subject_generator work, deferred** (see `workflow/todo.md`
"Canon needs a subject stricter than stretto"). This finding fixes only the campaign-introduced
crash.
