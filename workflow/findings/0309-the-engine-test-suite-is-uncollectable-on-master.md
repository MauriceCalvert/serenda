---
id: 0309
slug: the-engine-test-suite-is-uncollectable-on-master
severity: high
disposition: implemented
scope: tests/seam_pivot_test.py, src/planner
rules: [E009]
blocked_by: []
---

# The engine test suite is UNCOLLECTABLE on `master` — one stale import disables all 3105 tests

## Repro

At `master` (`61b99647`), from a checkout with its own `.venv`:

```bash
python -m pytest tests -q
```

```
ERROR tests/seam_pivot_test.py
tests\seam_pivot_test.py:17: in <module>
    from planner.harmonic_planner_dominant import _apply_seam_applied_dominant
E   ImportError: cannot import name '_apply_seam_applied_dominant' from
    'planner.harmonic_planner_dominant'
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
3105 tests collected, 1 error in 3.16s
```

`3105 tests collected` and then **`Interrupted`** — pytest aborts the whole run on a
collection error, so the count is a tally of what it *found*, not of what it *ran*. Zero
engine tests execute. Verified against `master`'s own blob, not merely inherited into a
branch.

## Root cause

`_apply_seam_applied_dominant` lives in `planner/harmonic_planner_seam.py`:

```
src/planner/harmonic_planner_seam.py:19:def _apply_seam_applied_dominant(
src/planner/harmonic_planner.py:62:from planner.harmonic_planner_seam import _apply_seam_applied_dominant
```

Production imports it from its real home. Only the test still names
`planner.harmonic_planner_dominant` — a module split moved the function and the test's
import line was not carried across with it. Likely origin `94b4a3a6`.

Nothing about the *behaviour* is broken: the seam pivot works and its seven tests pass
untouched once the import names the right module.

## Why it is filed at HIGH

The severity is not the import; it is what the import hides. A collection error is not a
red test among green ones — it is an **abort**, so the suite reports failure without having
run a single engine test. Anyone who runs `runtests.cmd`, sees `SUITE FAILURES`, and
attributes it to "the known seam_pivot error" is looking at a run in which nothing was
checked at all. That is strictly worse than a red test, which at least proves the other
3104 ran.

This is exactly how a regression reaches an integration gate unnoticed. It did: the
`s/prelude-texture` branch carried a genuine test regression
(`figuration_trading_test.py::check_no_voice_crossing_in_any_trading_bar`) through a rebase,
because the only run that would have caught it aborts before executing anything. The engine
suite has been a no-op for every session since the split.

E009 says run the tests at the gate. The gate has been returning "failed" without testing.

## What the abort has been hiding: 37 red tests on `master`

Running the suite with `--ignore=tests/seam_pivot_test.py` on `master` (`61b99647`) — the
first time it has executed at all since the split — gives:

```
37 failed, 3022 passed, 46 skipped in 1553.15s
```

Across eleven files, none of them related to the seam pivot:

| file | failures |
|---|---|
| `tests/analysis/ornament_compound_test.py` | 8 |
| `tests/body_length_test.py` | 5 |
| `tests/analysis/ornament_collapse_test.py` | 4 |
| `tests/assembly_test.py` | 4 (`FileNotFoundError`) |
| `tests/canon_invariant_test.py` | 2 |
| `tests/composition_guide_paths_test.py` | 2 |
| `tests/gait_test.py` | 2 |
| `tests/periodic_test.py` | 2 |
| `tests/analysis/readme_drift_test.py` | 1 (12 undocumented modules, 4 packages) |
| `tests/analysis/corpus_provenance_test.py`, `cell_transforms_test.py`, `composition_model_test.py`, `figuration_trading_test.py`, `import_root_test.py`, `notation_source_test.py`, `packaging_test.py` | 1 each |

These are **not** triaged here and this finding does not claim to own them; they are recorded
because they are the measure of the damage. Thirty-seven regressions accumulated behind an
abort that made every one of them invisible, and no session could have seen them without
first fixing the import.

## Resolution

`tests/seam_pivot_test.py:17` now imports from `planner.harmonic_planner_seam`, the module
that actually defines the function. One line; no production change.

```bash
python -m pytest tests/seam_pivot_test.py -q
```

```
7 passed in 0.23s
```

The engine root collects and runs entire again. The falsifier is the repro above: restoring
the `harmonic_planner_dominant` import must abort collection again.

**A guard is deliberately NOT added here.** The natural one — "assert every test module
imports" — is the suite itself; it already fails loudly and correctly. What failed was not
detection but attribution: the abort was read as a known-red test. The durable protection is
to treat *any* collection error as a stop rather than a tolerated fault, which is a habit,
not a checker. Filed so the habit has a written reason.

## Provenance

Found 2026-08-16 while integrating `s/prelude-texture`, running the full suite on the branch
and on a `git archive` of `master` side by side to separate inherited failures from new
ones. Both aborted identically, which is what identified `master` rather than the branch as
the owner.
