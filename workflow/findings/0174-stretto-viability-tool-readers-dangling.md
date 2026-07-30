---
id: 174
slug: stretto-viability-tool-readers-dangling
severity: low
disposition: open
scope: subject_generator
rules: [L001, L016, L019]
blocked_by: []
---

# subject_stats / subject_runner still read the removed SubjectScore.stretto_viability

Finding 0171 removed the vacuous `SubjectScore.stretto_viability` field. Its two
diagnostic-tool readers were deliberately LEFT at HEAD (not updated) because the
edit could not be landed cleanly in that finding's bounded overnight scope -- see
below. They now reference a field that no longer exists:

- `tools/subject_generator/subject_stats.py` -- the CLI's `_print_score` builds
  `field_map` with `"stretto_viability": result.stretto_viability` (line ~196) and
  `FUGUE_PRIORITY`/`INVENTION_PRIORITY` still list a `("stretto_viability", ...)`
  row. Running the CLI now raises `AttributeError` at `_print_score`.
- `tools/lab/subject_runner.py` -- the scores payload emits
  `"stretto_viability": score.stretto_viability` (line ~176). Running the lab
  runner now raises `AttributeError` at `_one_seed`.
- `tools/lab/static/index.html` -- `scoreTip` reads `s.stretto_viability`
  (line ~1094); harmless on its own but consistent with the runner above.

## Repro

`python tools/subject_generator/subject_stats.py --n 1` (or invoking the lab
`subject_runner`) -> `AttributeError: 'SubjectScore' object has no attribute
'stretto_viability'`.

Neither tool is imported by `src/` or by the test suite (verified by grep), so this
is a latent runtime fault in manually-invoked diagnostic/lab tooling only -- it does
not touch the composition path and no test goes red.

## Why 0171 deferred it (the blocker)

The pre-commit lawcheck lints the WHOLE staged `.py` file and enforces "any file you
touch must comply" (only M008 is grandfathered by git-date; L001/L016/L019 are not).
Both tool files carry pervasive PRE-EXISTING debt that a one-line reader removal
would then oblige a full cleanup of:

- `subject_stats.py`: ~30 `print()` calls in `_print_*` helpers (L016 -- library
  print; only `__main__`-guarded or `file=`-stream prints are exempt) and 3
  `try/except` blocks (L001 -- the optional-import degradation guards and the
  `generate` RuntimeError guard).
- `subject_runner.py`: 1 `try/except` catching per-seed `AssertionError` so one bad
  seed does not kill the lab batch (L001 -- removing it changes batch behaviour, and
  L001 has no "absolutely necessary" escape), plus 3 non-ASCII chars (L019).

Cleaning these to compliance is a behaviour-touching, operator-scope refactor
(de-fallback the optional imports per "fallback is a sin"; route report output
through a `file=`-stream or logging; reconsider the lab runner's per-seed guard),
well beyond finding 0171's scope. Fix the readers and the file-level lawcheck debt
together in one deliberate pass.
