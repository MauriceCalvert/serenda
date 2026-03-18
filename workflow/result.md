# Result: Bugfix — CS Transform Suffix + CS Kadenz Closing Degrees

## Code Changes

### Bug 1 — `_adjusted` suffix preserved
- **File:** `sg_transform.py:231`
- **Change:** `transform_name=strategy_name` → `transform_name=adjusted.transform_name`
- **Effect:** When `_adjust_for_consonance` nudges pitches and appends `_adjusted` to the transform name, that suffix is now carried into the candidate `TransformResult` instead of being discarded.

### Bug 2 — CS kadenz closing degrees threaded to solver
- **File:** `sg_generate.py:935` — Added `closing_degrees: frozenset[int] | None = None` parameter to `_solve_best_cs_safe`.
- **File:** `sg_generate.py:999` — Changed `closing_degrees=None` to `closing_degrees=closing_degrees` in `SolverContext` construction.
- **File:** `sg_generate.py:859` — Added `closing_degrees=cs_closing` to the kadenz call site in `_generate_cs_zone_by_zone` Step 3.
- **Effect:** `_compute_cs_closing_degrees` result is now threaded through to the solver, constraining the CS kadenz final degree to be consonant with the subject's final degree at all required Jv values.

## Chaz Diagnosis

All four checkpoint items confirmed:
1. `adjusted.transform_name` used in `candidates.append` — suffix preserved.
2. `_solve_best_cs_safe` accepts and threads `closing_degrees` to `SolverContext`.
3. Kadenz call site passes `cs_closing` as `closing_degrees`.
4. Tests: deferred to user per CLAUDE.md.

No other behaviour changed. No new constants or mechanisms added.
