---
id: 140
slug: compose-py-m008-module-size
severity: low
scope: tools/compose.py
rules: [M008]
blocked_by: []
disposition: implemented
---

# tools/compose.py exceeds the M008 module cap after the taxonomy CLI additions

The genre-taxonomy work added the `--occasion/--form/--idiom` flags and the
assembly routing (`_run_assembly`, the suite branch in `main`) to `tools/compose.py`.
Its `main` was kept under the function cap (parser + batch extracted to
`_build_parser`/`_run_batch`), but the MODULE now has 134 statements against the
M008 cap of 80 (it was under the cap on master). The commit that landed the
taxonomy was made with `--no-verify` (operator ruling 2026-07-06) precisely because
the pre-commit hook gates the whole touched file; this M008 is the one violation
that is genuinely new (the lab_core.py L001/L019 findings are pre-existing debt the
touch-gate surfaced, finding-worthy separately if ever cleaned).

## Repro

`python workflow/tools/lawcheck/lawcheck_run.py tools/compose.py` ->
`tools/compose.py:1: [M008] module has 134 statements (M008 cap 80)`.

## Fix

Split `compose.py` into a thin CLI facade + siblings the way `driver` was split
(driver_*): move the batch machinery (`_SeedTask`, `_SeedResult`, `_compose_seed`,
`_failed_row`, `_run_batch`), the publish path (`_run_publish`), and the assembly
path (`_run_assembly`) into a `compose_run.py` sibling; keep argument parsing +
`_brief_dict_from_args` + `main` in `compose.py`. `compose_test.py` exercises
`_brief_dict_from_args`/`_assert_home_key`, which stay, so the split is behaviour-
preserving.

## Resolution

Split exactly as prescribed. `tools/compose_run.py` (new sibling) holds
`_SeedTask`, `_SeedResult`, `_failed_row`, `_compose_seed`, `_run_batch`,
`_run_publish`, `_run_assembly` plus the `from driver import compose` those need;
`tools/compose.py` keeps the parser (`_build_parser`), the brief builder
(`_brief_dict_from_args`/`_assert_home_key`), and `main`. The facade adds its own
directory to `sys.path` (`_HERE`) so `from compose_run import ...` resolves both
as a script (`python tools/compose.py`) and when the test imports `tools.compose`
under pytest's `pythonpath = src .` (neither puts `tools/` on the path otherwise).

Verified: `lawcheck_run.py` clean on both files (compose.py now under the M008
module cap, was 134); `tests/compose_test.py` 16/16 green; a live
`--genre minuet --home-key C --seed 42` composes 0 faults through the batch path.
