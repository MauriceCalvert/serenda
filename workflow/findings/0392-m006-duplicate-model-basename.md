---
id: 392
slug: m006-duplicate-model-basename
severity: low
disposition: implemented
scope: tools.weave_prototype
rules: [M006]
blocked_by: []
---

## Problem

`workflow/tools/lawcheck/lawcheck_test.py::check_m006_holds_across_the_project` fails on master. Two
modules share the basename `model.py`:

- `src/annotation/model.py`, added at `9bf63589` (2026-07-08);
- `tools/weave_prototype/model.py`, added at `0b7ccd71` (2026-08-30).

Both were added after the M006 cutoff (`gitdate.CUTOFF`, 2026-06-29), so both are governed. The
project-wide check has existed since `25ede1c5` (2026-07-31). #0369's resolution records the failure
as pre-existing on master and independent of that change, but no open finding owns it.

## Repro

```
.venv\Scripts\python.exe -m pytest -q workflow\tools\lawcheck\lawcheck_test.py::check_m006_holds_across_the_project
```

## Fix sketch

Rename one of the two, with a descriptive suffix as the checker's message asks.

- `src/annotation/model.py` is a live annotation module.
- `tools/weave_prototype/model.py` is the weave prototype's sibling-imported module. 23 files in that
  directory import it as `from model import ...`, and `exb_tables.py` also has a function-level import.
  Nothing outside the directory imports it.

Renaming the prototype's module keeps the change inside the prototype. Rerun the check above and the
prototype's own tools afterwards.

## Why its own session

Operator ruling 2026-09-15: filed rather than renamed inside the planner-axis refusal, because the
rename touches the weave prototype's modules, outside that change.

## Resolution

2026-09-16, branch `s/drain-0916`. Following the fix sketch, the rename stays inside the prototype:
`tools/weave_prototype/model.py` is now `tools/weave_prototype/pitch_model.py`, named for what its
docstring says it holds (pitch, key and metre). Its 22 sibling importers each change their
`from model import` line; `exb_tables.py` has two, one at function level. No other line changed, and
nothing outside the directory imported the module. `src/annotation/model.py` is untouched.

Verified:
- `lawcheck_test.py::check_m006_holds_across_the_project` passes.
- Every prototype module compiles.
- `tools/weave_capture_frames.py --proto tools/weave_prototype` drives the prototype's build chain
  (`ex{a,b,c}_build` through `gate`, `ops`, `tables` and the renamed module). Its three frame
  modules are byte-identical before and after the rename, and before the rename they were already
  identical to the committed `src/weave/weave_example_{a,b,c}.py`.
