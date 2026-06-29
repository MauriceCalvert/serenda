# melody_checker_design — pre-commit law enforcement (broad, robust, strict)

The enforcement half of E007: a law without a falsifiable checker is a suggestion. This is the
full design of the `workflow/tools/lawcheck/` suite. Cheap tier is **built**; the rest is
**designed here, not yet built**. Implementation follows the same gated, tests-first discipline.

## 1. Principles

- **Broad** — cover every law that is cheaply and reliably checkable; name the rest explicitly as
  review-gates so nothing silently escapes enforcement.
- **Robust** — false positives are the enemy of adoption. Every checker carries explicit scoping
  (allowlists, exemptions, dunder/registry/layer rules) so it flags real breaches only.
- **Strict** — exit 1 on any hard-tier violation; no warning-that-passes for the hard tier. Only
  the lenient tier (inherently noisy laws) may warn.
- **Changed-files mode** — the pre-commit hook lints only the staged diff (`git diff --cached
  --diff-filter=ACM -- '*.py'`). Pre-existing violations never block; any file you touch must
  comply; new files comply fully. This resolves retroactivity for all laws at once.
- **Self-dogfooding** — every checker module is itself <= 80 SLOC (M008), ASCII (L019), try-free
  (L001), keyword-arg (L020), frozen-dataclass (L022); the suite passes its own checks.
- **Falsifiable (E007/N12)** — every checker ships a fixture it **rejects** and one it **passes**,
  in `lawcheck_test.py`. A checker that has never rejected is removed or fixed.

## 2. Architecture

```
workflow/tools/lawcheck/
  violation.py            frozen Violation{law, path, line, message}.format()
  check_<law>.py          one checker per law: check(*, path, source) -> list[Violation]
  lawcheck_run.py         driver: lint_paths(paths) -> violations; __main__ prints, exits 1
  lawcheck_test.py        reject + pass fixture per checker
  pre-commit.sample       changed-files hook (lawcheck staged .py, then validate.py)
  README.md               usage + tier status
```

Flat script dir (no package `__init__`), sibling imports — the `workflow/tools` convention
(matches `validate.py` / `findings_lib.py`). The findings validator (`validate.py`) is unchanged
and runs after lawcheck in the hook. Source that fails `ast.parse` raises (no try, L001/D015 —
broken source is unrecoverable instability).

## 3. The complete checker table

Status: **[built]** cheap tier; **[mod]** designed, high-value moderate; **[lenient]** designed,
noisy/scoped; **[review]** not lint.

| Law | Status | Mechanism | Checks | Rejecting fixture | Robustness / scoping |
|-----|--------|-----------|--------|-------------------|----------------------|
| L001 no try | built | AST | any `Try`/`TryStar` | a `try/except` | none — categorical |
| L016 no print | built | AST | bare `print()` in library | `print('x')` in a def | exempt inside `__main__` guard + `print(..., file=)` |
| L019 ASCII | built | byte scan | code point > 0x7F | a `->` arrow in a comment | none — `.py` only (YAML/docs separate) |
| L022 frozen | built | AST | `@dataclass` not `frozen=True` | bare `@dataclass class S` | escape via `# L022-exempt` (local scratch, e.g. BuildState) |
| A009 import-direction | mod | import-graph | executor imports planner | `entry/*` imports `planner/*` | layer map: `planner/*`=planner, `checker/*`=checker, `entry|cadence|episode/*`=executor; `common`/`composition_model`/`exordium`=infra (exempt); only executor/checker -> planner is rejected |
| M008 SLOC | mod | tokenize | module > 80 / function > 30 logical statements | a new 35-statement function | NEW files only (git creation date); tokenize logical statements (excl blank/comment/docstring/import); dataclass header counts once |
| M006 filenames | mod | filesystem | duplicate basename among NEW files | a 2nd `helper.py` | NEW files only; `__init__.py` exempt; descriptive suffixes are the fix |
| L018 init+registry | mod | AST | non-empty `__init__.py` | a re-export in `__init__` | exempt the A003 registry seam (`MODELS` dict + `get_model`) |
| A001 if-chains | mod | AST | 3+ `elif`, or 2+ `elif` all equality on one var | 4-branch model dispatch | heterogeneous-predicate chains allowed; only registry-shaped dispatch flagged |
| L020 keyword-args | lenient | AST | positional params without `/` | `def f(a, b):` | changed-files only (many existing); exempt dunders/operators/`__post_init__`, trailing `/`, `*args`/`**kwargs` |
| L002 magic numbers | lenient (warn) | AST | bare numeric literal outside a constant def | `return x + 12` | allow 0/1/2/-1, slice indices, constant RHS (`NAME = 42`), test files; inherently noisy -> warning |
| M007 YAML size | lenient (warn) | line count | `.yaml` > ~200 lines | a 250-line mixed file | soft cap; reports split candidates only; single deep structure exempt |
| D008 anti-patterns | review | — | post-realisation pitch fix, fix loops, separate passes | re-computing octave after emit | semantic intent; mandatory review on renderer-touching diffs, not lint |

## 4. Robustness mechanisms (shared)

- **Not-retroactive (M006, M008):** a file is "new" if its git add-date is after 2026-06-29
  (`git log --diff-filter=A --format=%aI -- <path>`); if git is unavailable, treat as exempt
  (fail open for grandfathering, never fail closed on an existing file).
- **Escape markers:** `# L022-exempt: <reason>` is the only one in the cheap tier; any future
  escape is an explicit, greppable marker with a reason, never a silent allowlist.
- **Layer map (A009):** the single source of truth for which dir is which layer lives in the
  A009 checker as a small constant; adding a layer is one edit + a fixture.
- **AST over regex** wherever structure matters (try, print, dataclass, keyword-args, if-chains);
  regex/byte-scan only for L019; line-count for M007.

## 5. Strictness and the gate

The hook runs lawcheck on the staged `.py`, then `validate.py`. Any **hard-tier** violation
(L001/L016/L019/L022/A009/M008/M006/L018/A001) -> exit 1 -> commit blocked. The **lenient tier**
(L002/M007) prints warnings but does not block (it is too noisy to gate). **D008** is enforced by
review, flagged automatically when a diff touches a renderer/realisation file.

## 6. Falsifiability and maintenance

- Adding a law = add `check_<law>.py` (<= 80 SLOC), register it in `lawcheck_run.py`'s
  `_CHECKERS`, add a reject + pass fixture to `lawcheck_test.py`. The reject fixture is mandatory
  (E007): if removing the detection does not fail a test, the checker proves nothing.
- The suite is run by `runtests.cmd` (Claude flags, does not run). Build new tiers in this order
  by value: **A009** (guards the coupling that bit the isolated-model) -> M008 -> L018 -> M006 ->
  A001 -> L020 -> L002 -> M007.

## 7. Build status

- **Built:** violation.py, check_no_try (L001), check_no_print (L016), check_ascii_only (L019),
  check_frozen_dataclass (L022), lawcheck_run.py, lawcheck_test.py (8 fixtures), pre-commit.sample,
  README.md. Not yet run -> `runtests.cmd` to confirm the fixtures reject/pass as designed.
- **Next:** the `[mod]` tier, A009 first.
