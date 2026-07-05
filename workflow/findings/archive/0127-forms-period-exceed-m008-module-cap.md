---
id: 127
slug: forms-period-exceed-m008-module-cap
severity: low
scope: src/figuration/fortspinnung/ (forms, period)
rules: [M008]
blocked_by: []
disposition: implemented
---

# forms.py and period.py exceed the M008 80-statement module cap

`forms.py` (116 logical statements) and `period.py` (86) are both over the
M008 module cap of 80. Committed 2026-07-04 with `--no-verify` under an explicit
operator override ("merge and prune regardless") so the leaping-head + 846-ending
feature could land; the split is deferred here rather than dropped.

- `forms.py` was **already over** at `master` (96) -- a pre-existing violation
  the fail-open `gitdate` path bug (see Repro) had been masking; the #0125/#0126
  work pushed it to 116 (`PreludeForm.head_riders`, the `pedal` field).
- `period.py` was under at `master` (74); the fix-D `cadential_close` +
  `_octave_near` + cadence constants pushed it to 86.

## Repro

The pre-commit `lawcheck` hook rejects a commit touching either file:

```
src/figuration/fortspinnung/forms.py:1: [M008] module has 116 statements (M008 cap 80)
src/figuration/fortspinnung/period.py:1: [M008] module has 86 statements (M008 cap 80)
```

Note a masking bug that gave FALSE PASSES to a manual
`lawcheck_run.py <path>` run: `gitdate.add_date` does
`git -C <Path(path).resolve().parent> log -- <path>`, so the repo-root-relative
`<path>` does not resolve from the file's own directory, git returns nothing, and
the fail-open branch treats the file as grandfathered (M008 skipped). The
pre-commit hook passes paths from the repo root and counts correctly. So
`lawcheck_run.py` invoked with a nested relative path silently under-reports
M008/M006 -- worth fixing so a manual pre-check matches the hook.

## Fix (design)

Split both modules (functional-core small modules, M008):

- `period.py`: extract the closes (`close_pac`/`close_tonic`/`cadential_close` +
  `_octave_near` + cadence constants) into a `cadence.py`; `prelude.py` imports
  from there. Drops period.py well under 80.
- `forms.py`: extract the defensive YAML parsers (`parse_figure`/`parse_texture`/
  `parse_station`/`parse_form`) into a `form_parse.py` importing `PreludeForm`
  from `forms.py`; move `load_form`/`form_names` with them (a one-way dependency,
  no cycle). Update the ~3 `load_form` importers.
- Also fix `gitdate.add_date` to resolve the path from the repo root so a manual
  `lawcheck_run.py` pre-check matches the hook (no more silent fail-open).

## Resolution

Resolved by the M008 retroactive sweep (@2691048, 2026-07-05): both modules were
split into functional-core siblings exactly as the fix design proposed.

- `forms.py` is now a 30-line facade re-exporting `PreludeForm`/`Station` from
  `forms_recipe`, the defensive parsers from `forms_parse`, and `load_form`/
  `form_names` from `forms_load` -- 0 counted statements.
- `period.py` dropped to 63 statements after the closes (`close_pac`/`close_tonic`/
  `cadential_close` + `_octave_near` + cadence constants) moved to `period_cadence`.

Verified with the M008 checker (check_m008._statement_lines/_spans) forced past the
gitdate grandfather gate: no module- or function-cap violation on either file.

Secondary sub-item also fixed in s/fixbatch-jul05 (2026-07-05).
`gitdate.add_date` now passes the file's ABSOLUTE path as the pathspec (git stays
anchored in the file's own directory, always inside the repo), so a
repo-root-relative path resolves regardless of the caller's cwd -- no more silent
fail-open grandfathering a manual `lawcheck_run.py <path>` pre-check. Falsifiable
fixtures added to `lawcheck_test.py` exercise the REAL git query (not the
`SERENDA_LAWCHECK_NEW` seam): they fail against the old add_date and pass against
the fix.
