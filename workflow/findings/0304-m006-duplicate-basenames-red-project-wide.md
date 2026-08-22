---
id: 0304
slug: m006-duplicate-basenames-red-project-wide
severity: medium
disposition: implemented
scope: src/analysis/device, src/analysis/proof, tools/analysis, src/realizer, src/subject_generator
rules: [M006, E007]
blocked_by: []
---

# The project-wide M006 sweep is RED on three duplicate basenames, and nothing tracks it

## Repro

```bash
python -m pytest workflow/tools/lawcheck/lawcheck_test.py -q
```

```
FAILED workflow/tools/lawcheck/lawcheck_test.py::check_m006_holds_across_the_project
  duplicate basename 'detect_eval.py': src/analysis/device/detect_eval.py, tools/analysis/detect_eval.py
  duplicate basename 'roundtrip.py':   src/analysis/proof/roundtrip.py,   tools/analysis/roundtrip.py
  duplicate basename 'spun_cell.py':   src/realizer/spun_cell.py,         src/subject_generator/spun_cell.py
1 failed, 121 passed
```

Six files, three collisions. All six exist at `master` (`ba605662`); every one post-dates
M006's 2026-06-29 grandfather date, so none is exempt.

## Why it is filed

M006 says source filenames created after 2026-06-29 must be unique across the entire
project. `check_m006` implements it and `lawcheck_test.py` sweeps the whole tree with it —
so the law HAS its falsifiable checker and the checker IS wired. It simply reports red and
has done for some time, which makes it worse than an unwired checker, not better: the suite
now carries a known failure, and a known failure is a failure everyone learns to scroll
past. The next real M006 violation lands in a test that is already red.

This is the same shape as #0250 (`domain_plan.py` red on three laws) and #0249's original
complaint (a red test nobody owned) — an enforcement that reports but is not acted on.

## What the collisions actually are

Each pair is a `src/` ↔ `tools/` split or a two-package split, and in every case the two
files do genuinely different jobs, so this is a NAMING defect, not duplicated logic:

| basename | the pair | what the split is |
|---|---|---|
| `detect_eval.py` | `src/analysis/device/` vs `tools/analysis/` | the library pre-gate vs the workset-level runner |
| `roundtrip.py` | `src/analysis/proof/` vs `tools/analysis/` | the judgement (plan stage 5) vs the tool that calls it — `tools/` says so in its own docstring |
| `spun_cell.py` | `src/realizer/` vs `src/subject_generator/` | spinning a cell through one chord vs the imitative SUBJECT/cell law (operator 2026-07-13, rescoped 2026-08-04) |

That the `tools/` docstrings already explain which half is which is the argument that
renaming is safe: the distinction is understood, only the filenames lost it.

## Fix sketch

Give each the descriptive suffix M006 asks for, at the call sites too (A009 import
direction is unaffected — these are renames within a package). The `tools/` half is the
cheaper rename in two of the three pairs, being an entry point with few importers.

Falsifier: `check_m006_holds_across_the_project` goes green, and a fixture restoring one
pair must make it red again.

## Decide first, in one line

Whether M006's "not retroactive" clause is meant to reach these at all. All six post-date
the grandfather date, so the checker is right on its own terms — but if the operator judges
a `src/` ↔ `tools/` pair to be a sanctioned mirror rather than a collision, then M006 needs
that exemption written into the law and the checker, and this closes as `wontfix` with the
law amended. That is a named review-gate (E007), not something the checker can settle.

## Provenance

Hit 2026-08-15 while integrating the humanisation playability guard: the branch's own
lawcheck was clean (`--new-only` subtracts the parent baseline) but the project-wide sweep
in `lawcheck_test.py` was red on these six files, all inherited. Not caused by that work,
out of its scope, filed rather than carried.

## Resolution

`check_m006_holds_across_the_project` is green. The collision set had shifted since filing:
`spun_cell.py` was already resolved upstream (the `src/subject_generator/` copy is gone), and
a NEW pair `spelling.py` (`src/counterpoint/` vs `src/output/`) had appeared. Renamed with
descriptive suffixes, updating every importer and usage string in the same commit:

- `tools/analysis/detect_eval.py` → `detect_eval_workset.py` (the workset runner; a CLI entry
  with zero code importers). Two prose mentions in `analysis_engine.py` updated.
- `tools/analysis/roundtrip.py` → `roundtrip_cli.py` (the tool that calls the `analysis.proof`
  judgement; CLI entry, zero code importers). The `analysis.proof.roundtrip` gate keeps its
  name, so the specs citing `analysis/proof/roundtrip.py` are untouched.
- `src/counterpoint/spelling.py` → `counterpoint_spelling.py` (renamed this half rather than
  `output/spelling.py`, which is cited in `laws.md` L026 and several specs — renaming it would
  churn normative docs). Four importers updated.
