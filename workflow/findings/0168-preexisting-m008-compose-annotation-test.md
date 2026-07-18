---
id: 168
slug: preexisting-m008-compose-annotation-test
severity: low
scope: tools/compose.py, tests/annotation_build_test.py
rules: [M008]
blocked_by: []
disposition: implemented
---

# Pre-existing M008 over-cap: `compose.py` and `annotation_build_test.py` (both 83 > 80)

Two post-2026-06-29 modules stand at **83 logical statements**, over the M008 module
cap of 80:

- `tools/compose.py` (created 2026-07-06) -- the CLI argument wall (`_build_parser`).
- `tests/annotation_build_test.py` (created 2026-07-08) -- the annotation-build test.

Both were **already at 83 on master** (`a9aab8c`): master carries this debt. The
`s/stretto` annotation-header work touched both files without adding statements
(`compose.py` delta 0 -- a pure `--annotate` block replacement; `annotation_build_test.py`
restored to 83 after the header-test rewrite), so the branch does not worsen the debt.
lawcheck surfaces it now only because it lints **changed** files with a pure `>80` gate
and does not re-grandfather a touched post-2026-06-29 module.

Kept out of the `s/stretto` change deliberately: reducing either module is an
unrelated refactor (removing/moving CLI arguments; restructuring the test's `Check*`
classes) with its own re-test surface, and the CLAUDE.md rule is that changes stay
canonical and surgical -- so the debt is filed, not silently carried.

## Repro
```
python workflow/tools/lawcheck/lawcheck_run.py tools/compose.py tests/annotation_build_test.py
# tools/compose.py:1: [M008] module has 83 statements (M008 cap 80)
# tests/annotation_build_test.py:1: [M008] module has 83 statements (M008 cap 80)
```

## Resolution path
- `compose.py`: the module is almost entirely `parser.add_argument(...)` statements.
  Extract a cohesive argument group (e.g. the render/publish/notation flags) into a
  helper module that registers them onto the parser, dropping `_build_parser` and the
  module under 80. The argument wall is not the control flow (its own docstring says so).
- `annotation_build_test.py`: split the `Check*` classes across two test modules
  (build vs header/running), or lift the shared `_annotation()` fixture into a helper,
  so each test module is under 80.

## Resolution

Both over-cap modules were reduced by extracting a cohesive, control-flow-free group
into a new sibling module -- no behaviour change.

- `tools/compose.py` (83 -> **76**): the eight render/publish/notation flags
  (`--humanise`, `--mechanical`, `--target`, `--publish`, `--index`, `--reverb`,
  `--pdf`, `--annotate`) -- already the last eight `add_argument` calls in
  `_build_parser` -- move verbatim into a new registrar
  `tools/compose_render_args.py` (**9** SLOC) whose `add_render_publish_args(parser)`
  is called last in `_build_parser`, so the flag order (and `--help` listing) is
  byte-identical. The now-unused `HUMANISATION_DEFAULT_PROFILE` import moved with the
  `--humanise` default.
- `tests/annotation_build_test.py` (83 -> **70**): the shared fixture (`_f`, `_plan`,
  `_brief`, `_scores`, `_annotation`) lifts into a new helper
  `tests/annotation_fixtures.py` (**13** SLOC, not a `_test.py` module so pytest does
  not collect it), imported back under the original names via
  `from tests.annotation_fixtures import _f, build_sample_annotation as _annotation,
  sample_brief as _brief, sample_plan as _plan` -- so every `Check*` method body is
  unchanged.

Falsifiable checks (all pass):
- `python workflow/tools/lawcheck/lawcheck_run.py tools/compose.py
  tools/compose_render_args.py tests/annotation_build_test.py
  tests/annotation_fixtures.py` -> exit 0, **zero `[M008]` lines**. Exact SLOC:
  compose.py 76, compose_render_args.py 9, annotation_build_test.py 70,
  annotation_fixtures.py 13 -- all <= 80.
- `python -m pytest tests/annotation_build_test.py -q` -> **15 passed**.
- `python tools/compose.py --help` -> exit 0, still lists every moved flag
  (`--humanise/--mechanical/--target/--publish/--index/--reverb/--no-reverb/
  --pdf/--no-pdf/--annotate/--no-annotate`).
