---
id: 174
slug: stretto-viability-tool-readers-dangling
severity: low
disposition: implemented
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

## Resolution (2026-07-31)

All three dangling readers are gone and the CLI runs:
`python tools/subject_generator/subject_stats.py --n 1` now prints its full report
(five components, correct weights) instead of raising `AttributeError`.

Rather than delete three lines, the duplication that produced them was removed. The CLI
carried its OWN copies of the scorer's weight tables (`FUGUE_PRIORITY` /
`INVENTION_PRIORITY`) and they had drifted twice over: they still listed
`stretto_viability`, the field #0171 deleted, and `harmonic_clarity`, a component **no
`SubjectScore` field has ever had** -- it was silently aliased to `tonal_answer_compat` in
the local `field_map`.

So the component ORDER became data at its source (A007). `subject_scorer` gains
`FUGUE_COMPONENTS` / `INVENTION_COMPONENTS` beside its weight vectors -- they were prose
comments stating exactly that order -- and `score` now builds its components tuple BY NAME
from them, with an assert that the two vectors stay the same length (an unequal `zip` would
silently drop a term). Behaviour is identical; the comment is now executable.

`subject_stats` imports both, so the report cannot drift from the scorer again, and reads
each value with `getattr` instead of a hand-written map.

Also cleared, in the same file: the `try/except RuntimeError` around `generate`. `raise
RuntimeError` occurs nowhere in `src/subject_generator/`, so it was unreachable -- and the
generator asserts, which should stop a diagnostic run rather than be swallowed. That was the
file's only remaining lawcheck violation.

`tools/lab/static/index.html`: "six components" -> "five", and the `s.stretto_viability`
line deleted.

### The stated blocker was mostly stale

This finding deferred on "~30 `print()` calls (L016) and 3 `try/except` (L001)". Measured
today: `check_no_print` was widened to exempt `tools/` wholesale, so **none** of the prints
fire, and only ONE `try` remained -- the dead one above. The multi-law cleanup it feared had
already evaporated; only `subject_runner.py` still needed its L001/L019 clearing, which
#0212 did in the same commit (same staged file, one hook gate).
