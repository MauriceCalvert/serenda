---
id: 392
slug: m006-duplicate-model-basename
severity: low
disposition: open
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
